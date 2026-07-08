from engine.io_drivers.artnet_library import Output
from .base import BaseDriver
from common import model
from common import util


class ArtnetOutputDriver(BaseDriver, model.drivers.ArtnetOutputDriver):
    def initialize(self, *args, **kwargs):
        self.artnet_output = None
        self.last_artnet_values = bytes(512)
        super().initialize(*args, **kwargs)

    def deinitialize(self):
        if self.artnet_output:
            self.artnet_output.close()
        super().deinitialize()

    def apply_settings(self, settings):
        super().apply_settings(settings)

        if self.artnet_output:
            self.artnet_output.close()
            self.artnet_output = None

        if self.enabled:
            self.artnet_output = Output(settings["host"], settings["port"], settings["use_ipv6"], settings["use_broadcast"])

    def send_output_values(self, pipeline):
        if self.artnet_output:
            artnet_output_values = pipeline.generate_dmx_output_values(self.settings["path"], from_nsvm=self.main_loop.backend=="nsvm")
            if artnet_output_values is not None:
                self._send_artnet_values(artnet_output_values)
            else:
                self._resend_artnet_values()

    def resend_previous_output_values(self):
        if self.artnet_output:
            self._resend_artnet_values()

    def _send_artnet_values(self, artnet_values):
        try:
            self.artnet_output.sendUniverse(self.settings["artnet_universe"], artnet_values)
        except BaseException:
            util.print_error_message(f"Error when sending {self.name} output:")
            return
        self.last_artnet_values = artnet_values

    def _resend_artnet_values(self):
        self._send_artnet_values(self.last_artnet_values)