import threading
from . import pyDMX

class TransmitterThread:
    def __init__(self):
        self.updated = False
        self.channels = bytes(512)
        self.updated_cv = threading.Condition()
        self.stopped_event = threading.Event()
        self.thread = threading.Thread(target=self.threadfunc)
        self.running = False
        
    def start(self):
        self.thread.start()

    def stop(self):
        with self.updated_cv:
            self.running = False
            self.updated = True
            self.updated_cv.notify()
        self.stopped_event.set()
        self.thread.join()

    def threadfunc(self):
        self.running = True
        self.openDMXInterfaceLoop()
        while True:
            with self.updated_cv:
                while not self.updated:
                    self.updated_cv.wait()
                if not self.running:
                    return
                self.updated = False
                channels = self.channels[:]
            try:
                self.dmxt.sendChannels(channels)
            except OSError:
                self.dmxt = None
                self.openDMXInterfaceLoop()

    def openDMXInterfaceLoop(self):
        while self.running:
            try:
                self.dmxt = pyDMX.DMXTransmitter()
                return
            except OSError:
                pass
            self.stopped_event.wait(5)
    
    def sendChannels(self, channels : bytes):
        if not (len(channels) > 0 and len(channels) <= 512):
            raise ValueError("len(channels) must be in range 1 ... 512")
        
        with self.updated_cv:
            self.channels = channels
            self.updated = True
            self.updated_cv.notify()

    def resendChannels(self):
        with self.updated_cv:
            self.updated = True
            self.updated_cv.notify()
