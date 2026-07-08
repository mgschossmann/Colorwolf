from gi.repository import Gtk
from gi.repository import GLib

import evdev

from common.evdev_util import abs_code_to_name
from common.evdev_util import get_normalized_axis_value


class EvdevAxisChooserDialog(Gtk.Dialog):
    def __init__(self, parent_window, path, raw=False):
        super().__init__(self, title="Select axis...", parent=parent_window)
        self.path = path
        self.raw = raw
        self.destroyed = False
        self.autodetecting = False
        self.selected_axis = None

        self.add_buttons(
            Gtk.STOCK_CANCEL,
            Gtk.ResponseType.CANCEL,
            Gtk.STOCK_OK,
            Gtk.ResponseType.OK,
        )

        # abs_code, abs_name, raw value
        self.model = Gtk.ListStore(int, str, int, float)

        self.tree_view = Gtk.TreeView(model=self.model)
        self.tree_view.set_search_column(-1)

        self.selection = self.tree_view.get_selection()
        self.selection.set_mode(Gtk.SelectionMode.SINGLE)
        self.selection.connect("changed", self.row_selected_callback)

        abs_name_renderer = Gtk.CellRendererText()
        abs_name_column = Gtk.TreeViewColumn("Axis", abs_name_renderer, text=1)
        abs_name_column.set_property("expand", True)
        self.tree_view.append_column(abs_name_column)

        if self.raw:
            abs_value_renderer = Gtk.CellRendererText()
            abs_value_column = Gtk.TreeViewColumn("Value", abs_value_renderer, text=2)
            self.tree_view.append_column(abs_value_column)
        else:
            abs_value_renderer = Gtk.CellRendererText()
            abs_value_column = Gtk.TreeViewColumn("Raw Value", abs_value_renderer, text=3)
            self.tree_view.append_column(abs_value_column)

        self.tree_view.connect("row-activated", self.row_activated_callback)

        scrolled_tree_view = Gtk.ScrolledWindow()
        scrolled_tree_view.add(self.tree_view)

        selection_display = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)


        self.autodetect_button = Gtk.Button(label="Autodetect")
        self.autodetect_button.connect("clicked", self.autodetect_button_callback)

        selection_display.pack_start(self.autodetect_button, False, False, 8)

        self.selected_axis_label = Gtk.Label(label="double click to select an axis")
        selection_display.pack_end(self.selected_axis_label, False, False, 8)

        self.get_content_area().pack_end(selection_display, False, False, 4)
        self.get_content_area().pack_end(scrolled_tree_view, True, True, 0)

        self.get_content_area().show_all()
        
        self.set_default_size(400, 600)

    def set_selected_axis(self, abs_code, update_iter=False):
        if update_iter:
            iter = self.model.get_iter_first()
            while iter is not None:
                if self.model.get_value(iter, 0) == abs_code:
                    self.selection.select_iter(iter)
                    self.tree_view.set_cursor(self.model.get_path(iter), None, False)
                    return
                iter = self.model.iter_next(iter)

        self.selected_axis = abs_code
        self.autodetecting = False
        self.selected_axis_label.set_label("selected: " + abs_code_to_name(abs_code))
        self.autodetect_button.set_sensitive(True)

    def autodetect_button_callback(self, button):
        self.autodetecting = True
        self.selected_axis_label.set_label("move an axis to select it")
        self.autodetect_button.set_sensitive(False)

    def row_activated_callback(self, tree_view, path, column):
        iter = self.model.get_iter(path)
        if iter is not None:
            self.selection.select_iter(iter)
            self.response(Gtk.ResponseType.OK)

    def row_selected_callback(self, selection):
        model, iter = self.selection.get_selected()
        if iter is not None:
            abs_code = self.model.get_value(iter, 0)
            self.set_selected_axis(abs_code)

    def oninput(self, _fd, _condition, _userdata):
        for event in self.device.read():
            if self.autodetecting:
                if event.type == evdev.ecodes.EV_ABS:
                    self.set_selected_axis(event.code, update_iter=True)

        for row in self.model:
            absinfo = self.device.absinfo(row[0])
            row[2] = absinfo.value
            row[3] = get_normalized_axis_value(absinfo)

        return True

    def run(self):
        if self.destroyed:
            raise RuntimeError("Attempt to run EvdevAxisChooserDialog twice")
        self.device = evdev.InputDevice(self.path)
        capabilities = self.device.capabilities()

        if evdev.ecodes.EV_ABS in capabilities:
            for abs_code, absinfo in capabilities[evdev.ecodes.EV_ABS]:
                abs_name = abs_code_to_name(abs_code)
                self.model.append([abs_code, abs_name, absinfo.value, get_normalized_axis_value(absinfo)])

        source_identifier = GLib.unix_fd_add_full(GLib.PRIORITY_DEFAULT, self.device.fd, GLib.IOCondition.IN, self.oninput, None)
        try:
            response = super().run()
        finally:
            GLib.source_remove(source_identifier)
            self.device.close()

        self.destroy()
        self.destroyed = True

        if response == Gtk.ResponseType.OK:
            return self.selected_axis
        
        return None
