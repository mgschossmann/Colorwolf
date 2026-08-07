import selectors

from engine.io_drivers.evdev.active_device import ActiveEvdevDevice
from .base import BaseDriver
from common import model


class EvdevInputDriver(BaseDriver, model.drivers.EvdevInputDriver):
    def initialize(self, *args, **kwargs):
        self.evdev_devices = []
        self.evdev_fds = []
        super().initialize(*args, **kwargs)

    def apply_settings(self, settings):
        super().apply_settings(settings)

        if not self.enabled:
            for device in self.evdev_devices:
                fd = device.get_fd()
                device.close()
                self.sel.unregister(fd)
            self.evdev_devices = []
        else:
            already_open_paths = set()
            for device in self.evdev_devices[:]:
                if device.path in settings["devices"]:
                    device.set_patching(settings["devices"][device.path])
                    already_open_paths.add(device.path)
                else:
                    fd = device.get_fd()
                    device.close()
                    self.sel.unregister(fd)
                    self.evdev_devices.remove(device)

            for path in settings["devices"]:
                if path not in already_open_paths:
                    device = ActiveEvdevDevice(path, settings["devices"][path])
                    self.sel.register(device.get_fd(), selectors.EVENT_READ, lambda fd, mask, device=device: device.process_input())
                    self.evdev_devices.append(device)

        self.evdev_fds = [device.get_fd() for device in self.evdev_devices]

    def dispatch_input_values(self, pipeline):
        pipeline.dispatch_evdev_inputs(self.evdev_devices)