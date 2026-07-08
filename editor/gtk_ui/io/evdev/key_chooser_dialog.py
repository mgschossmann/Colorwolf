from gi.repository import Gtk
from gi.repository import GLib

import evdev

from common.evdev_util import key_code_to_name
from common.evdev_util import sw_code_to_name


class EvdevKeyChooserDialog(Gtk.Dialog):
    def __init__(self, parent_window, path):
        super().__init__(self, title="Select key...", parent=parent_window)
        self.path = path
        self.destroyed = False
        self.autodetecting = False
        self.selected_key = None
        self.selected_is_switch = False
        self.switches = {}

        self.add_buttons(
            Gtk.STOCK_CANCEL,
            Gtk.ResponseType.CANCEL,
            Gtk.STOCK_OK,
            Gtk.ResponseType.OK,
        )

        # key_code, key_name, pressed, is_switch
        self.model = Gtk.ListStore(int, str, bool, bool)

        self.tree_view = Gtk.TreeView(model=self.model)
        self.tree_view.set_search_column(-1)

        self.selection = self.tree_view.get_selection()
        self.selection.set_mode(Gtk.SelectionMode.SINGLE)
        self.selection.connect("changed", self.row_selected_callback)

        key_name_renderer = Gtk.CellRendererText()
        key_name_column = Gtk.TreeViewColumn("Key", key_name_renderer, text=1)
        key_name_column.set_property("expand", True)
        self.tree_view.append_column(key_name_column)

        pressed_renderer = Gtk.CellRendererToggle()
        self.tree_view.append_column(Gtk.TreeViewColumn("Pressed", pressed_renderer, active=2))

        self.tree_view.connect("row-activated", self.row_activated_callback)

        scrolled_tree_view = Gtk.ScrolledWindow()
        scrolled_tree_view.add(self.tree_view)

        selection_display = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)


        self.autodetect_button = Gtk.Button(label="Autodetect")
        self.autodetect_button.connect("clicked", self.autodetect_button_callback)

        selection_display.pack_start(self.autodetect_button, False, False, 8)

        self.selected_key_label = Gtk.Label(label="double click to select a key")
        selection_display.pack_end(self.selected_key_label, False, False, 8)

        self.get_content_area().pack_end(selection_display, False, False, 4)
        self.get_content_area().pack_end(scrolled_tree_view, True, True, 0)

        self.get_content_area().show_all()
        
        self.set_default_size(400, 600)

    def set_selected_key(self, key_code, is_switch=False, update_iter=False):
        if update_iter:
            iter = self.model.get_iter_first()
            while iter is not None:
                if self.model.get_value(iter, 0) == key_code and self.model.get_value(iter, 3) == is_switch:
                    self.selection.select_iter(iter)
                    self.tree_view.set_cursor(self.model.get_path(iter), None, False)
                    return
                iter = self.model.iter_next(iter)

        self.selected_key = key_code
        self.selected_is_switch = is_switch
        self.autodetecting = False
        if is_switch:
            self.selected_key_label.set_label("selected: " + sw_code_to_name(key_code))
        else:
            self.selected_key_label.set_label("selected: " + key_code_to_name(key_code))
        self.autodetect_button.set_sensitive(True)

    def autodetect_button_callback(self, button):
        self.autodetecting = True
        self.selected_key_label.set_label("press a key or button to select it")
        self.autodetect_button.set_sensitive(False)

    def row_selected_callback(self, selection):
        model, iter = self.selection.get_selected()
        if iter is not None:
            key_code = self.model.get_value(iter, 0)
            is_switch = self.model.get_value(iter, 3)
            self.set_selected_key(key_code, is_switch=is_switch)

    def row_activated_callback(self, tree_view, path, column):
        iter = self.model.get_iter(path)
        if iter is not None:
            self.selection.select_iter(iter)
            self.response(Gtk.ResponseType.OK)

    def oninput(self, _fd, _condition, _userdata):
        for event in self.device.read():
            if event.type == evdev.ecodes.EV_KEY:
                if self.autodetecting:
                    if event.value == 1 or event.value == 2:    # key_down  or key_hold
                        self.set_selected_key(event.code, update_iter=True)
            if event.type == evdev.ecodes.EV_SW:
                self.switches[event.code] = event.value
                if self.autodetecting:
                    self.set_selected_key(event.code, is_switch=True, update_iter=True)

        active_keys = self.device.active_keys()

        for i in range(self.num_keys):
            row = self.model[i]
            row[2] = row[0] in active_keys

        for i in range(self.num_keys, len(self.model) - self.num_keys):
            row = self.model[i]
            row[2] = bool(self.switches[row[0]])

        return True

    def run(self):
        if self.destroyed:
            raise RuntimeError("Attempt to run EvdevKeyChooserDialog twice")
        self.device = evdev.InputDevice(self.path)
        capabilities = self.device.capabilities()

        self.num_keys = 0
        if evdev.ecodes.EV_KEY in capabilities:
            for key_code in capabilities[evdev.ecodes.EV_KEY]:
                key_name = key_code_to_name(key_code)
                self.model.append([key_code, key_name, False, False])
                self.num_keys += 1

        if evdev.ecodes.EV_SW in capabilities:
            for sw_code in capabilities[evdev.ecodes.EV_SW]:
                sw_name = sw_code_to_name(sw_code)
                self.model.append([sw_code, sw_name, False, True])
                self.switches[sw_code] = 0

        source_identifier = GLib.unix_fd_add_full(GLib.PRIORITY_DEFAULT, self.device.fd, GLib.IOCondition.IN, self.oninput, None)
        try:
            response = super().run()
        finally:
            GLib.source_remove(source_identifier)
            self.device.close()

        self.destroy()
        self.destroyed = True

        if response == Gtk.ResponseType.OK:
            return self.selected_key, self.selected_is_switch

        return None, False
