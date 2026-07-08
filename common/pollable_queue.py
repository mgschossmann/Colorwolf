import ctypes as _ctypes
import queue as _queue
import os as _os

class PollableQueue:
    def __init__(self, maxsize=256):
        self._queue = _queue.Queue(maxsize=maxsize)
        self.fd = self._createEventfd()

    @staticmethod
    def _createEventfd():
        libc = _ctypes.CDLL(None)

        libc.eventfd.argtypes = (_ctypes.c_uint, _ctypes.c_int)
        libc.eventfd.restype = _ctypes.c_int

        # initial value = 0; flags = 0
        eventfd = libc.eventfd(_ctypes.c_uint(0), _ctypes.c_int(0))

        return eventfd

    def put(self, obj):
        """
            Puts an object into the queue. This call can block.
        """
        
        # We do not lock here. As a consequence, it can happen, that
        # the object is already received by a already running call
        # of get_all and the next call of get_all will return zero
        # objects
        self._queue.put(obj)
        _os.write(self.fd, bytes(_ctypes.c_uint64(1)))

    def get_all(self):
        """
            Reading is only allowed from one thread.
        """
        count = _ctypes.c_uint64.from_buffer(bytearray(_os.read(self.fd, 8))).value
        for _ in range(count):
            yield self._queue.get_nowait()

    def close(self):
        _os.close(self.fd)