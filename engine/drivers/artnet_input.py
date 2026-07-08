import selectors

from engine.io_drivers.artnet_library import Input
from .base import BaseDriver
from common import model
from common import util


class ArtnetInputDriver(BaseDriver, model.drivers.ArtnetInputDriver):
    def initialize(self, *args, **kwargs):
        self.artnet_input = None
        super().initialize(*args, **kwargs)

    def apply_settings(self, settings):
        super().apply_settings(settings)

        if self.enabled:
            old_universes = {}
            if self.artnet_input:
                old_universes = self.artnet_input.universes
                self.sel.unregister(self.artnet_input.get_fd())
                self.artnet_input.close()
                self.artnet_input = None

            try:
                self.artnet_input = Input(settings["universes"], settings["host"], settings["port"], settings["use_ipv6"])
                self.sel.register(self.artnet_input.get_fd(), selectors.EVENT_READ, lambda fd, mask: self.artnet_input.update())
            except BaseException:
                util.print_error_message("Could not create artnet input.")
                self.artnet_input = None

            if self.artnet_input:
                self.artnet_input.init_universes(old_universes)
        else:
            if self.artnet_input:
                self.sel.unregister(self.artnet_input.get_fd())
                self.artnet_input.close()
                self.artnet_input = None

    def dispatch_input_values(self, pipeline):
        if self.artnet_input:
            pipeline.dispatch_artnet_input(self.settings["path_prefix"], self.artnet_input, to_nsvm=self.main_loop.backend=="nsvm")