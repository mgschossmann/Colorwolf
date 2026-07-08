from common import model
from engine.replayed_object import ReplayedObject, replayedmethod


class BaseDriver(model.drivers.BaseDriver, ReplayedObject):
    def initialize(self, main_loop):
        self.main_loop = main_loop
        self.sel = main_loop.sel
        super().initialize()

    def deinitialize(self):
        pass

    @replayedmethod
    def apply_settings(self, settings: dict):
        print(f"Applying {self.name} settings", settings)
        super().apply_settings(settings)

    def dispatch_input_values(self, pipeline):
        pass

    def send_output_values(self, pipeline):
        pass

    def resend_previous_output_values(self):
        pass