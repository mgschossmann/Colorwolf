import selectors
import socket

import engine.io_drivers.osc as osc

from .base import BaseDriver
from common import model


class OscInputDriver(BaseDriver, model.drivers.OscInputDriver):
    def initialize(self, *args, **kwargs):
        self.osc_in_socket = None
        self.collected_input_osc_messages = []
        super().initialize(*args, **kwargs)

    def apply_settings(self, settings):
        super().apply_settings(settings)

        if self.osc_in_socket is not None:
            self.sel.unregister(self.osc_in_socket)
            self.osc_in_socket.close()
            self.osc_in_socket = None

        if self.enabled:
            self.osc_in_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.osc_in_socket.bind((settings["host"], settings["port"]))
            self.sel.register(self.osc_in_socket, selectors.EVENT_READ, self._read_messages)

    def _read_messages(self, fd, mask):
        buf = self.osc_in_socket.recv(4096)
        msg, buf_remain = osc.Message.fromBuffer(buf)

        if msg is None or buf_remain != b"":
            print("OSC DECODING FAILURE")
        else:
            self.collected_input_osc_messages.append(msg)

    def dispatch_input_values(self, pipeline):
        pipeline.dispatch_osc_messages_simple(self.collected_input_osc_messages)
        self.collected_input_osc_messages = []