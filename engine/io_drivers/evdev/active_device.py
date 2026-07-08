import copy

import evdev

from common.evdev_util import get_normalized_axis_value

class ActiveEvdevDevice:
    def __init__(self, path, patching):
        self.path = path
        self.device = evdev.InputDevice(self.path)
        self.set_patching(patching)

        self.switch_states = {}

    def set_patching(self, patching):
        self.patching = copy.deepcopy(patching)
        self.patching.setdefault("key_states", [])
        self.patching.setdefault("key_presses", [])
        self.patching.setdefault("key_releases", [])
        self.patching.setdefault("axis_positions", [])
        self.patching.setdefault("axis_raw_positions", [])

        self.key_state_paths = {code: path for ((code, is_switch), path) in self.patching["key_states"] if not is_switch}
        self.key_press_paths = {code: path for ((code, is_switch), path) in self.patching["key_presses"] if not is_switch}
        self.key_release_paths = {code: path for ((code, is_switch), path) in self.patching["key_releases"] if not is_switch}
        self.sw_state_paths = {code: path for ((code, is_switch), path) in self.patching["key_states"] if is_switch}
        self.sw_press_paths = {code: path for ((code, is_switch), path) in self.patching["key_presses"] if is_switch}
        self.sw_release_paths = {code: path for ((code, is_switch), path) in self.patching["key_releases"] if is_switch}

        self.axis_position_paths = {code: path for (code, path) in self.patching["axis_positions"]}
        self.axis_raw_position_paths = {code: path for (code, path) in self.patching["axis_raw_positions"]}

        self.reset_counters()

    def reset_counters(self):
        self.key_presses = {code: 0 for ((code, is_switch), path) in self.patching["key_presses"] if not is_switch}
        self.key_releases = {code: 0 for ((code, is_switch), path) in self.patching["key_releases"] if not is_switch}
        self.sw_presses = {code: 0 for ((code, is_switch), path) in self.patching["key_presses"] if is_switch}
        self.sw_releases = {code: 0 for ((code, is_switch), path) in self.patching["key_releases"] if is_switch}

    @staticmethod
    def increment_output_counter(output, path, amount):
        if path == "":
            return
        if path in output:
            output[path] += amount
        else:
            output[path] = amount

    def dispatch_counters(self, output):
        for code in self.key_presses:
            self.increment_output_counter(output, self.key_press_paths[code], self.key_presses[code])

        for code in self.key_releases:
            self.increment_output_counter(output, self.key_release_paths[code], self.key_releases[code])

        for code in self.sw_presses:
            self.increment_output_counter(output, self.sw_press_paths[code], self.sw_presses[code])

        for code in self.sw_releases:
            self.increment_output_counter(output, self.sw_release_paths[code], self.sw_releases[code])

        self.reset_counters()

    @staticmethod
    def write_to_output(output, path, value):
        if path != "":
            if path in output:
                print("Warning: Evdev driver writes to the same variable multiple times")
            output[path] = value

    def dispatch_key_states(self, output):
        active_keys = self.device.active_keys()
        for code, path in self.key_state_paths.items():
            self.write_to_output(output, path, code in active_keys)

        for code, path in self.sw_state_paths.items():
            if code in self.switch_states:
                self.write_to_output(output, path, self.switch_states[code] == 1)
            else:
                self.write_to_output(output, path, False)

    def dispatch_axis_positions(self, output):
        for code, path in self.axis_raw_position_paths.items():
            self.write_to_output(output, path, self.device.absinfo(code).value)

        for code, path in self.axis_position_paths.items():
            absinfo = self.device.absinfo(code)
            value = get_normalized_axis_value(absinfo)
            self.write_to_output(output, path, value)


    def close(self):
        self.device.close()

    def get_fd(self):
        return self.device.fd

    def process_input(self):
        for event in self.device.read():
            if event.type == evdev.ecodes.EV_KEY:
                if event.value == 1 and event.code in self.key_presses:
                    self.key_presses[event.code] += 1
                if event.value == 0 and event.code in self.key_releases:
                    self.key_releases[event.code] += 1
            elif event.type == evdev.ecodes.EV_SW:
                self.switch_states[event.code] = event.value
                if event.value == 1 and event.code in self.sw_presses:
                    self.sw_presses[event.code] += 1
                if event.value == 0 and event.code in self.sw_releases:
                    self.sw_releases[event.code] += 1

