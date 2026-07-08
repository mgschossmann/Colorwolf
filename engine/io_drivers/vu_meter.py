import jack
import numpy as np
import threading


class VUMeter():
    def __init__(self, softness, num_channels):
        self.softness = softness
        self.num_channels = num_channels
        self.new_weight = 0.1**softness

        self.settings_lock = threading.Lock()

        self.client = jack.Client('Pipelined Nodesystem')
        self.ports = [self.client.inports.register(f"VU Meter #{i}") for i in range(num_channels)]
        self.rms = [0.0 for i in range(num_channels)]
        self.last_rms = self.rms[:]

        self.samplerate = self.client.samplerate
        self.blocksize = self.client.blocksize

        self.client.set_process_callback(self.process_callback)
        self.client.set_samplerate_callback(self.samplerate_callback)
        self.client.set_blocksize_callback(self.blocksize_callback)
        self.client.set_shutdown_callback(self.shutdown_callback)

        self.update_weight()

        self.client.activate()

    def samplerate_callback(self, samplerate):
        with self.settings_lock:
            self.samplerate = samplerate
            self.update_weight()

    def blocksize_callback(self, blocksize):
        with self.settings_lock:
            self.blocksize = blocksize
            self.update_weight()

    def update_weight(self):
        self.new_weight = 0.1**(self.softness*self.samplerate/48000*1024/self.blocksize)

    def process_callback(self, blocksize):
        with self.settings_lock:
            for i, port in enumerate(self.ports):
                buf = port.get_array()
                new_rms = np.std(buf)
                self.rms[i] = new_rms * self.new_weight + self.rms[i] * (1-self.new_weight)
                self.last_rms = self.rms[:]

    def shutdown_callback(self, status, reason):
        print('JACK shutdown', reason, status)

    def stop(self):
        self.client.deactivate()
        self.client.close()

    def change_num_channels(self, num_channels):
        with self.settings_lock:
            if num_channels > self.num_channels:
                new_ports = [self.client.inports.register(f"VU Meter #{i}") for i in range(self.num_channels, num_channels)]
                self.ports += new_ports
                self.rms += [0.0 for i in range(self.num_channels, num_channels)]
                self.last_rms += [0.0 for i in range(self.num_channels, num_channels)]
            elif num_channels < self.num_channels:
                self.ports, old_ports = self.ports[:num_channels], self.ports[num_channels:]
                for port in old_ports:
                    port.unregister()
                self.rms = self.rms[:num_channels]
                self.last_rms = self.last_rms[:num_channels]
            self.num_channels = num_channels

    def change_softness(self, softness):
        with self.settings_lock:
            self.softness = softness
            self.update_weight()
