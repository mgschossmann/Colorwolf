from abc import ABC, abstractmethod
import copy

import evdev
from gi.repository import Gtk

from .evdev.patching_dialog import EvdevPatchingDialog


class SettingProp(ABC):
    def __init__(self, key, name):
        self.name = name
        self.key = key

    def install_widgets(self, grid, start_row):
        label = Gtk.Label.new(self.name)
        label.set_halign(Gtk.Align.START)
        grid.attach(label, 0, start_row, 2, 1)
        grid.attach(self.widget, 2, start_row, 2, 1)
        return start_row+1

    @abstractmethod
    def set_value(self, value):
        pass

    @abstractmethod
    def get_value(self):
        pass


class StringSettingProp(SettingProp):
    def __init__(self, key, name):
        super().__init__(key, name)
        self.widget = Gtk.Entry()
        self.widget.set_hexpand(True)

    def set_value(self, value):
        self.widget.set_text(value)

    def get_value(self):
        return self.widget.get_text()


class IntegerSettingProp(SettingProp):
    def __init__(self, key, name, min, max):
        super().__init__(key, name)
        self.widget = Gtk.SpinButton.new_with_range(min, max, 1)
        self.widget.set_hexpand(True)

    def set_value(self, value):
        self.widget.set_value(value)

    def get_value(self):
        return int(self.widget.get_value())


class FloatSettingProp(SettingProp):
    def __init__(self, key, name, min, max, step, digits):
        super().__init__(key, name)
        self.widget = Gtk.SpinButton.new_with_range(min, max, step)
        self.widget.set_digits(digits)
        self.widget.set_hexpand(True)

    def set_value(self, value):
        self.widget.set_value(value)

    def get_value(self):
        return self.widget.get_value()


class BoolSettingProp(SettingProp):
    def __init__(self, key, name):
        super().__init__(key, name)
        self.widget = Gtk.CheckButton.new_with_label(name)

    def install_widgets(self, grid, start_row):
        grid.attach(self.widget, 2, start_row, 2, 1)
        return start_row+1

    def set_value(self, value):
        self.widget.set_active(value)

    def get_value(self):
        return self.widget.get_active()


class IntegerListSettingProp(SettingProp):
    def __init__(self, key, name, min, max):
        super().__init__(key, name)
        self.widget = Gtk.Entry()
        self.widget.set_hexpand(True)
        self.min = min
        self.max = max

    def set_value(self, value):
        self.widget.set_text(", ".join(str(u) for u in sorted(value)))

    def get_value(self):
        text = self.widget.get_text()
        try:
            value = set(int(e.strip()) for e in text.split(",") if int(e.strip()) >= self.min and int(e.strip()) <= self.max)
        except Exception:
            value = set()
        self.set_value(value)
        return value


class EvdevDevicesSettingProp(SettingProp):
    def __init__(self, key, name):
        super().__init__(key, name)
        self.model = Gtk.ListStore(str, str, str, str, str)

        self.patches = {}

        tree_view = Gtk.TreeView(model=self.model)

        device_name_renderer = Gtk.CellRendererText()
        device_name_column = Gtk.TreeViewColumn("Name", device_name_renderer, text=0)
        device_name_column.set_property("expand", True)
        tree_view.append_column(device_name_column)

        device_path_renderer = Gtk.CellRendererText()
        tree_view.append_column(Gtk.TreeViewColumn("Path", device_path_renderer, text=1))

        #device_path_renderer = Gtk.CellRendererText()
        #tree_view.append_column(Gtk.TreeViewColumn("Physical", device_path_renderer, text=2))

        device_vendor_renderer = Gtk.CellRendererText()
        tree_view.append_column(Gtk.TreeViewColumn("Vendor", device_vendor_renderer, text=3))

        device_product_renderer = Gtk.CellRendererText()
        tree_view.append_column(Gtk.TreeViewColumn("Product", device_product_renderer, text=4))

        tree_view.connect("row-activated", self.row_activated_callback)

        self.selection = tree_view.get_selection()
        self.selection.set_mode(Gtk.SelectionMode.SINGLE)

        self.scrolled_tree_view = Gtk.ScrolledWindow()
        self.scrolled_tree_view.set_property("expand", True)
        self.scrolled_tree_view.add(tree_view)

        self.buttons_box = Gtk.Box(spacing=8)
        self.reload_button = Gtk.Button.new_from_icon_name("gtk-refresh", Gtk.IconSize.BUTTON)
        self.edit_button = Gtk.Button.new_from_icon_name("gtk-edit", Gtk.IconSize.BUTTON)

        self.reload_button.connect("clicked", lambda btn: self.reload_device_list())
        self.edit_button.connect("clicked", self.edit_button_callback)

        self.buttons_box.pack_start(self.reload_button, True, True, 0)
        self.buttons_box.pack_start(self.edit_button, True, True, 0)

        self.reload_device_list()

    def reload_device_list(self):
        self.model.clear()
        for path in evdev.list_devices()[::-1]:
            device = evdev.InputDevice(path)
            name = device.name
            phys = device.phys
            vendor = f"{device.info.vendor:#06x}"
            product = f"{device.info.product:#06x}"
            device.close()
            self.model.append([name, path, phys, vendor, product])

    def edit_button_callback(self, button):
        model, iter = self.selection.get_selected()
        if iter is not None:
            path = self.model.get_value(iter, 1)
            self.edit_patching(path)

    def row_activated_callback(self, tree_view, path, column):
        iter = self.model.get_iter(path)
        if iter is not None:
            path = self.model.get_value(iter, 1)
            self.edit_patching(path)

    def edit_patching(self, path):
        window = self.scrolled_tree_view.get_ancestor(Gtk.Window)

        if path in self.patches:
            old_patch = self.patches[path]
        else:
            old_patch = {}
        dialog = EvdevPatchingDialog(window, path, old_patch)

        self.patches[path] = dialog.run()

    def install_widgets(self, grid, start_row):
        grid.attach(self.scrolled_tree_view, 0, start_row, 4, 1)
        grid.attach(self.buttons_box, 0, start_row+1, 2, 1)
        return start_row+2

    def set_value(self, value):
        self.patches = copy.deepcopy(value)

    def get_value(self):
        return copy.deepcopy({path:patching for path, patching in self.patches.items() if len(patching.keys()) > 0})


class SettingsPage:
    def __init__(self, driver, notebook, props, title, description):
        self.props = props
        self.driver = driver

        grid = Gtk.Grid()
        grid.set_column_spacing(10)
        grid.set_row_spacing(6)

        current_row = 0
        for prop in props:
            current_row = prop.install_widgets(grid, current_row)

        page = Gtk.Box.new(Gtk.Orientation.VERTICAL, 6)
        page.set_margin_start(10)
        page.set_margin_end(10)
        page.set_margin_top(10)
        page.set_margin_bottom(10)

        description_label = Gtk.Label.new(description)
        description_label.set_halign(Gtk.Align.START)

        self.enable_checkbutton = Gtk.CheckButton.new_with_label("Enable")

        top_bar = Gtk.Box.new(Gtk.Orientation.HORIZONTAL, 20)
        top_bar.pack_start(description_label, True, True, 0)
        top_bar.pack_end(self.enable_checkbutton, False, True, 0)

        page.pack_start(top_bar, False, True, 0)
        page.pack_start(Gtk.Separator(), False, True, 0)
        page.pack_start(grid, True, True, 0)

        load_active_settings_button = Gtk.Button.new_with_label("Load active settings")
        load_defaults_button = Gtk.Button.new_with_label("Load defaults")
        apply_button = Gtk.Button.new_with_label("Apply device settings")

        buttons_box = Gtk.Box.new(Gtk.Orientation.HORIZONTAL, 20)
        buttons_box.pack_start(load_active_settings_button, False, False, 0)
        buttons_box.pack_start(load_defaults_button, False, False, 0)

        buttons_box.pack_end(apply_button, False, False, 0)
        page.pack_end(buttons_box, False, False, 0)

        tab_label = Gtk.Label.new(title)
        tab_label.set_halign(Gtk.Align.START)
        notebook.append_page(page, tab_label)

        load_active_settings_button.connect("clicked", self.load_active_settings_callback)
        load_defaults_button.connect("clicked", self.load_defaults_callback)
        apply_button.connect("clicked", self.apply_callback)

        self.load_active_settings_callback(load_active_settings_button)

    def export_settings_description(self):
        return {prop.key:prop.get_value() for prop in self.props}

    def load_settings(self, settings):
        for prop in self.props:
            prop.set_value(settings[prop.key])
        self.enable_checkbutton.set_active(settings["enabled"])

    def load_active_settings_callback(self, button):
        self.load_settings(self.driver.settings)

    def load_defaults_callback(self, button):
        self.load_settings(self.driver.default_settings)
            
    def apply_callback(self, button):
        settings = self.export_settings_description()
        settings["enabled"] = self.enable_checkbutton.get_active()
        self.driver.apply_settings(settings)


class IOView(Gtk.Window):
    def __init__(self, io_setup):
        super().__init__()
        self.io_setup = io_setup

        self.outer_notebook = Gtk.Notebook()
        self.outer_notebook.set_tab_pos(Gtk.PositionType.LEFT)

        self.inputs_notebook = Gtk.Notebook()
        self.inputs_notebook.set_tab_pos(Gtk.PositionType.LEFT)

        self.outputs_notebook = Gtk.Notebook()
        self.outputs_notebook.set_tab_pos(Gtk.PositionType.LEFT)

        inputs_label = Gtk.Label.new("IN")
        outputs_label = Gtk.Label.new("OUT")
        inputs_label.set_vexpand(True)
        outputs_label.set_vexpand(True)

        self.outer_notebook.append_page(self.inputs_notebook, inputs_label)
        self.outer_notebook.append_page(self.outputs_notebook, outputs_label)

        osc_in_props = [
            StringSettingProp("host", "Host"),
            IntegerSettingProp("port", "Port", 1, 65535)
        ]
        SettingsPage(
            io_setup.osc_input_driver,
            self.inputs_notebook,
            osc_in_props,
            "OSC",
            "Open Sound Control: Initialize variables\nfrom packets matching the variable's input paths."
        )

        evdev_props = [
            EvdevDevicesSettingProp("devices", "Devices")
        ]
        SettingsPage(
            io_setup.evdev_input_driver,
            self.inputs_notebook,
            evdev_props,
            "evdev",
                "Access various linux input devices like keyboards, mice, joysticks...\n"
                "Requires the user to be part of the 'input' group.\n"
                "This can be changed with the terminal command \"sudo usermod -aG input $USER\"\n"
                "(Warning: This enables unprivileged programs to read all your input)"
            )

        vumeter_props = [
            StringSettingProp("path", "Input Path"),
            IntegerSettingProp("num_channels", "Number of Channels", 0, 65535),
            FloatSettingProp("softness", "Softness", 0, 8, 0.001, 3)
        ]
        SettingsPage(
            io_setup.vumeter_input_driver,
            self.inputs_notebook,
            vumeter_props,
            "VU Meter",
            "Monitor volume levels of Jack audio inputs."
        )

        artnet_in_props = [
            StringSettingProp("path_prefix", "Input Path Prefix"),
            StringSettingProp("host", "Host"),
            IntegerSettingProp("port", "Port", 1, 65535),
            IntegerListSettingProp("universes", "Universes", 0, 65535),
            BoolSettingProp("use_ipv6", "Use IPv6"),
        ]
        SettingsPage(
            io_setup.artnet_input_driver,
            self.inputs_notebook,
            artnet_in_props,
            "Art-Net",
                "Receive DMX via the Art-Net protocol.\n"
                "This program only implements a very basic subset of Art-Net.\n"
                "Universes must be a comma-separated list of (decimal) universe numbers"
        )

        dmx_props = [
            StringSettingProp("path", "Output Path")
        ]
        SettingsPage(
            io_setup.ftdi_dmx_output_driver,
            self.outputs_notebook,
            dmx_props,
            "USB DMX",
            "Output DMX on the first detected FTDI FT232RL chip."
        )

        for index, driver in enumerate(io_setup.artnet_output_drivers):
            artnet_props = [
                StringSettingProp("path", "Output Path"),
                StringSettingProp("host", "Host"),
                IntegerSettingProp("port", "Port", 1, 65535),
                IntegerSettingProp("artnet_universe", "Art-Net Universe", 0, 65535),
                BoolSettingProp("use_ipv6", "Use IPv6"),
                BoolSettingProp("use_broadcast", "Use Broadcast")
            ]
            SettingsPage(
                driver,
                self.outputs_notebook,
                artnet_props,
                f"Art-Net {index+1}",
                "Output DMX via the Art-Net protocol.\nThis program only implements a very basic subset of Art-Net."
            )

        osc_out_props = [
            StringSettingProp("host", "Host"),
            IntegerSettingProp("port", "Port", 1, 65535)
        ]
        SettingsPage(
            io_setup.osc_output_driver,
            self.outputs_notebook,
            osc_out_props,
            "OSC",
            "Open Sound Control: Uses the variable's output paths as OSC paths to send values to."
        )

        self.add(self.outer_notebook)
        self.connect("delete-event", lambda *args: self.hide_on_delete())

        self.show_all()
        self.hide()