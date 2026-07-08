from common import model
from engine import drivers

from engine.replayed_object import ReplayedObject

class IOSetup(model.IOSetup, ReplayedObject):
    drivers_module = drivers

    def resolve_tree_path(self, tree_path):
        if len(tree_path) >= 1 and tree_path[0] in self.drivers_by_name:
            return self.drivers_by_name[tree_path[0]].resolve_tree_path(tree_path[1:])
        return super().resolve_tree_path(tree_path)

    def initialize(self, main_loop):
        self.osc_input_driver.initialize(main_loop)
        self.evdev_input_driver.initialize(main_loop)
        self.vumeter_input_driver.initialize(main_loop)
        self.artnet_input_driver.initialize(main_loop)
        self.osc_output_driver.initialize(main_loop)
        self.ftdi_dmx_output_driver.initialize(main_loop)
        for artnet_output_driver in self.artnet_output_drivers:
            artnet_output_driver.initialize(main_loop)

    def dispatch_input_values(self, pipeline):
        self.osc_input_driver.dispatch_input_values(pipeline)
        self.evdev_input_driver.dispatch_input_values(pipeline)
        self.vumeter_input_driver.dispatch_input_values(pipeline)
        self.artnet_input_driver.dispatch_input_values(pipeline)
    
    def send_output_values(self, pipeline):
        self.ftdi_dmx_output_driver.send_output_values(pipeline)
        for artnet_output_driver in self.artnet_output_drivers:
            artnet_output_driver.send_output_values(pipeline)
        self.osc_output_driver.send_output_values(pipeline)

    def resend_previous_output_values(self):
        self.ftdi_dmx_output_driver.resend_previous_output_values()
        for artnet_output_driver in self.artnet_output_drivers:
            artnet_output_driver.resend_previous_output_values()

    def deinitialize(self):
        self.ftdi_dmx_output_driver.deinitialize()
        for artnet_output_driver in self.artnet_output_drivers:
            artnet_output_driver.deinitialize()
        self.vumeter_input_driver.deinitialize()