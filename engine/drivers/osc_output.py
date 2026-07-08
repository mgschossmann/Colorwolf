import socket

from .base import BaseDriver
from common import model


class OscOutputDriver(BaseDriver, model.drivers.OscOutputDriver):
    def initialize(self, *args, **kwargs):
        self.osc_out_socket = None
        super().initialize(*args, **kwargs)

    def apply_settings(self, settings):
        super().apply_settings(settings)
        if self.osc_out_socket is not None:
            self.osc_out_socket.close()
            self.osc_out_socket = None

        if self.enabled:
            self.osc_out_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    def send_output_values(self, pipeline):
        if self.osc_out_socket is not None:
            output_messages = pipeline.generate_osc_output_messages()
            self._send_osc_messages(output_messages)

    def _send_osc_messages(self, messages):
        for message in messages:
            self.osc_out_socket.sendto(message.toBuffer(), (self.settings["host"], self.settings["port"]))