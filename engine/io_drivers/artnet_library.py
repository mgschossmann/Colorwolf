import socket as _socket
import _struct as _struct
import random as _random

class Output():
    def __init__(self, host="localhost", port=0x1936, ipv6=False, broadcast=False):
        self._port = port
        self._host = host
        self._ipv6 = ipv6 
        self._broadcast = broadcast
        self._flowlabel = _random.randint(1, (1<<20) - 1)
        if ipv6:
            self._sock = _socket.socket(_socket.AF_INET6, _socket.SOCK_DGRAM)
        else:
            self._sock = _socket.socket(_socket.AF_INET, _socket.SOCK_DGRAM)
        if broadcast:
            self._sock.setsockopt(_socket.SOL_SOCKET, _socket.SO_BROADCAST, 1)
    
    def sendUniverse(self, universe, values):
        if len(values) > 512 or len(values) < 2 or len(values) % 2 != 0:
            raise ValueError("values must have an even length from 2 to 512")
        MESSAGE = (b"Art-Net\0"
                   + b"\0\x50"
                   + b"\x00\x0e"
                   + b"\0\0" 
                   + _struct.pack("<H", universe)+_struct.pack(">H", len(values))+values)

        if self._ipv6:
            # send link-local
            self._sock.sendto(MESSAGE, (self._host, self._port, self._flowlabel, 2))
        else:
            self._sock.sendto(MESSAGE, (self._host, self._port))

    def close(self):
        self._sock.close()



class Input():
    def __init__(self, universes, host="localhost", port=0x1936, ipv6=False):
        self.ipv6 = ipv6
        if ipv6:
            self._sock = _socket.socket(_socket.AF_INET6, _socket.SOCK_DGRAM)
        else:
            self._sock = _socket.socket(_socket.AF_INET, _socket.SOCK_DGRAM)
        self._sock.bind((host, port))
        self._sock.setblocking(0)
        
        self.universes = {}
        for u in universes:
            self.universes.update({u: bytearray(512)})
        self.potentially_changed_universes = set()

    def update(self):
        while True:
            try:
                data, src = self._sock.recvfrom(1024)
            except BlockingIOError:
                break                                               # no more packet left
            
            if(data[:8] != b"Art-Net\0"):
                continue
            if(data[8:10] != b"\x00\x50"):
                continue
            if(data[10:12] != b"\x00\x0e"):
                continue
            universe_nr = (data[15] << 8) + data[14]
            length = (data[16] << 8) + data[17]
            if length > 512:
                continue                                            # out of specs
            if len(data) < 18 + length:                             # packet too short
                continue
            if universe_nr in self.universes.keys():
                self.universes[universe_nr][0:length] = data[18:18+length]
                self.potentially_changed_universes.add(universe_nr)

    def add_universe(self, universe_nr):
        if universe_nr not in self.universes:
            self.universes[universe_nr] = bytearray(512)

    def remove_universe(self, universe_nr):
        if universe_nr in self.universes:
            del self.universes[universe_nr]

    def set_universes(self, universes):
        new_universes = {}
        for universe_nr in universes:
            if universe_nr in self.universes:
                new_universes[universe_nr] = self.universes[universe_nr]
            else:
                new_universes[universe_nr] = bytearray(512)

        self.universes = new_universes

    def init_universes(self, universes):
        for universe_nr in universes:
            if universe_nr in self.universes:
                self.universes[universe_nr] = universes[universe_nr]

    def get_fd(self):
        return self._sock

    def clear_potentially_changed_universes(self):
        self.potentially_changed_universes.clear()

    def close(self):
        self._sock.close()
