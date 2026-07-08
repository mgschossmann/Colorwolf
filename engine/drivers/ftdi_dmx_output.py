from engine.io_drivers.dmx.transmitter_thread import TransmitterThread
from .base import BaseDriver
from common import model


class FtdiDmxOutputDriver(BaseDriver, model.drivers.FtdiDmxOutputDriver):
    def initialize(self, *args, **kwargs):
        self.dmx_thread = None
        super().initialize(*args, **kwargs)

    def deinitialize(self):
        if self.dmx_thread:
            self.dmx_thread.stop()
        super().deinitialize()

    def apply_settings(self, settings):
        super().apply_settings(settings)

        self.dmx_path = settings["path"]

        if not self.enabled and self.dmx_thread:
            self.dmx_thread.stop()
            self.dmx_thread = None

        if self.enabled and not self.dmx_thread:
            self.dmx_thread = TransmitterThread()
            self.dmx_thread.start()

    def send_output_values(self, pipeline):
        if self.dmx_thread:
            dmx_output_values = pipeline.generate_dmx_output_values(self.settings["path"], from_nsvm=self.main_loop.backend=="nsvm")
            if dmx_output_values is not None:
                self.dmx_thread.sendChannels(dmx_output_values)
            else:
                self.dmx_thread.resendChannels()

    def resend_previous_output_values(self):
        if self.dmx_thread:
            self.dmx_thread.resendValues()