from engine.io_drivers.vu_meter import VUMeter
from .base import BaseDriver
from common import model
from common import util


class VumeterInputDriver(BaseDriver, model.drivers.VumeterInputDriver):
    def initialize(self, *args, **kwargs):
        self.vumeter = None
        super().initialize(*args, **kwargs)

    def deinitialize(self):
        if self.vumeter:
            self.vumeter.stop()
        super().deinitialize()

    def apply_settings(self, settings):
        super().apply_settings(settings)

        if self.enabled:
            if self.vumeter:
                self.vumeter.change_num_channels(settings["num_channels"])
                self.vumeter.change_softness(settings["softness"])
            else:
                try:
                    self.vumeter = VUMeter(settings["softness"], settings["num_channels"])
                except BaseException:
                    util.print_error_message("Could not start Jack client:")
                    self.vumeter = None
        else:
            if self.vumeter:
                self.vumeter.stop()
                self.vumeter = None

    def dispatch_input_values(self, pipeline):
        if self.vumeter:
            pipeline.dispatch_vumeter_values(self.settings["path"], self.vumeter.last_rms)
