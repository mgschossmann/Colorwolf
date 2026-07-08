from . import drivers
from common import settings

class IOSetup:
    drivers_module = drivers

    def __init__(self, *,
            osc_input_settings=drivers.OscInputDriver.default_settings,
            evdev_input_settings=drivers.EvdevInputDriver.default_settings,
            vumeter_input_settings=drivers.VumeterInputDriver.default_settings,
            artnet_input_settings=drivers.ArtnetInputDriver.default_settings,
            osc_output_settings=drivers.OscOutputDriver.default_settings,
            ftdi_dmx_output_settings=drivers.FtdiDmxOutputDriver.default_settings,
            artnet_output_settings=[drivers.ArtnetOutputDriver.default_settings.copy() for _ in range(settings.num_artnet_universes)]
    ):
        self.osc_input_driver = self.drivers_module.OscInputDriver(self, "OSC Input", osc_input_settings)
        self.evdev_input_driver = self.drivers_module.EvdevInputDriver(self, "Evdev Input", evdev_input_settings)
        self.vumeter_input_driver = self.drivers_module.VumeterInputDriver(self, "VUMeter Input", vumeter_input_settings)
        self.artnet_input_driver = self.drivers_module.ArtnetInputDriver(self, "Art-Net Input", artnet_input_settings)
        self.osc_output_driver = self.drivers_module.OscOutputDriver(self, "OSC Output", osc_output_settings)
        self.ftdi_dmx_output_driver = self.drivers_module.FtdiDmxOutputDriver(self, "FTDI-DMX", ftdi_dmx_output_settings)
        self.artnet_output_drivers = [self.drivers_module.ArtnetOutputDriver(self, f"Art-Net Output {i+1}", settings) for i, settings in enumerate(artnet_output_settings)]

        all_drivers = [
            self.osc_input_driver,
            self.evdev_input_driver,
            self.vumeter_input_driver,
            self.artnet_input_driver,
            self.osc_output_driver,
            self.ftdi_dmx_output_driver,
            *self.artnet_output_drivers
        ]

        self.drivers_by_name = {
            driver.name: driver for driver in all_drivers
        }
        
        self.model = None