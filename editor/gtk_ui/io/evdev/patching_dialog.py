import json

from gi.repository import Gtk

from .key_chooser_dialog import EvdevKeyChooserDialog
from .axis_chooser_dialog import EvdevAxisChooserDialog

from common.evdev_util import abs_code_to_name
from common.evdev_util import key_sw_code_to_name

class PatchListView(Gtk.Box):
    def __init__(self, name_column_title, path, dialog_type, code_to_name_func, **kwargs):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        self.path = path
        self.dialog_type = dialog_type
        self.code_to_name_func = code_to_name_func
        self.kwargs = kwargs

        # code, is_switch, name, input_path
        self.model = Gtk.ListStore(int, bool, str, str)

        tree_view = Gtk.TreeView(model=self.model)
        tree_view.set_search_column(-1)
        tree_view.set_size_request(-1, 50)

        tree_view.connect("row-activated", self.row_activated_callback)

        self.selection = tree_view.get_selection()
        self.selection.set_mode(Gtk.SelectionMode.SINGLE)

        name_renderer = Gtk.CellRendererText()
        self.name_column = Gtk.TreeViewColumn(name_column_title, name_renderer, text=2)
        tree_view.append_column(self.name_column)

        input_path_renderer = Gtk.CellRendererText()
        input_path_renderer.connect("edited", self.callback_input_path_edited)
        input_path_renderer.set_property("editable", True)
        input_path_column = Gtk.TreeViewColumn("Input Path", input_path_renderer, text=3)
        tree_view.append_column(input_path_column)


        button_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        
        button_add = Gtk.Button.new_from_icon_name("gtk-add", Gtk.IconSize.BUTTON)
        button_remove = Gtk.Button.new_from_icon_name("gtk-remove", Gtk.IconSize.BUTTON)

        button_add.connect("clicked", self.callback_button_add)
        button_remove.connect("clicked", self.callback_button_remove)

        button_box.pack_start(button_add, True, True, 0)
        button_box.pack_start(button_remove, True, True, 0)

        self.pack_start(tree_view, True, True, 0)
        self.pack_start(button_box, False, False, 0)
        self.props.margin = 8

        self.tree_view = tree_view

    def open_chooser_dialog(self):
        window = self.get_ancestor(Gtk.Window)

        dialog = self.dialog_type(window, self.path, **self.kwargs)
        if self.dialog_type == EvdevKeyChooserDialog:
            code, is_switch = dialog.run()
            name = self.code_to_name_func(code, is_switch)
        else:
            code, is_switch = dialog.run(), False
            name = self.code_to_name_func(code)

        return code, is_switch, name

    def callback_button_add(self, button):
        code, is_switch, name = self.open_chooser_dialog()

        if code is not None:
            self.model.append([code, is_switch, name, ""])

    def callback_button_remove(self, button):
        model, iter = self.selection.get_selected()
        if iter is not None:
            self.model.remove(iter)

    def row_activated_callback(self, tree_view, path, column):
        if column == self.name_column:
            iter = self.model.get_iter(path)
            if iter is not None:
                code, is_switch, name = self.open_chooser_dialog()
                if code is not None:
                    self.model.set_value(iter, 0, code)
                    self.model.set_value(iter, 1, is_switch)
                    self.model.set_value(iter, 2, name)

    def callback_input_path_edited(self, cell_renderer_text, path, new_text):
        iter = self.model.get_iter_from_string(path)
        self.model.set_value(iter, 3, new_text)

    def reset_patch(self):
        self.model.clear()

    def refresh_model(self):
        self.tree_view.set_model(None)
        self.tree_view.set_model(self.model)

    def add_patch(self, patch):
        for row in patch:
            if self.dialog_type == EvdevKeyChooserDialog:
                self.model.append([*row[0], self.code_to_name_func(*row[0]), row[1]])
            else:
                self.model.append([row[0], False, self.code_to_name_func(row[0]), row[1]])

    def get_patch(self):
        if self.dialog_type == EvdevKeyChooserDialog:
            return [((row[0], row[1]), row[3]) for row in self.model]
        else:
            return [(row[0], row[3]) for row in self.model]


class EvdevPatchingDialog(Gtk.Dialog):
    def __init__(self, parent_window, path, old_patch):
        super().__init__(self, title="Patching...", parent=parent_window)
        self.path = path
        self.destroyed = False
        self.old_patch = old_patch

        self.add_buttons(
            Gtk.STOCK_CANCEL,
            Gtk.ResponseType.CANCEL,
            Gtk.STOCK_OK,
            Gtk.ResponseType.OK,
        )

        scrolled_tree_views = Gtk.ScrolledWindow()
        tree_view_list = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        scrolled_tree_views.add(tree_view_list)


        self.key_state_list_view = PatchListView("Key", self.path, EvdevKeyChooserDialog, key_sw_code_to_name)
        key_state_expander = Gtk.Expander.new("Key/Button states")
        key_state_expander.set_expanded(True)
        key_state_expander.add(self.key_state_list_view)
        tree_view_list.pack_start(key_state_expander, False, False, 0)

        self.key_press_list_view = PatchListView("Key", self.path, EvdevKeyChooserDialog, key_sw_code_to_name)
        key_press_expander = Gtk.Expander.new("Key/Button press events")
        key_press_expander.set_expanded(True)
        key_press_expander.add(self.key_press_list_view)
        tree_view_list.pack_start(key_press_expander, False, False, 0)

        self.key_release_list_view = PatchListView("Key", self.path, EvdevKeyChooserDialog, key_sw_code_to_name)
        key_release_expander = Gtk.Expander.new("Key/Button release events")
        key_release_expander.set_expanded(True)
        key_release_expander.add(self.key_release_list_view)
        tree_view_list.pack_start(key_release_expander, False, False, 0)

        self.axis_position_list_view = PatchListView("Axis", self.path, EvdevAxisChooserDialog, abs_code_to_name, raw=False)
        axis_position_expander = Gtk.Expander.new("Axis positions")
        axis_position_expander.set_expanded(True)
        axis_position_expander.add(self.axis_position_list_view)
        tree_view_list.pack_start(axis_position_expander, False, False, 0)

        self.axis_raw_list_view = PatchListView("Axis", self.path, EvdevAxisChooserDialog, abs_code_to_name, raw=True)
        axis_raw_expander = Gtk.Expander.new("Raw axis positions")
        axis_raw_expander.set_expanded(True)
        axis_raw_expander.add(self.axis_raw_list_view)
        tree_view_list.pack_start(axis_raw_expander, False, False, 0)

        load_button = Gtk.Button(label="Load...")
        save_button = Gtk.Button(label="Save...")
        load_button.connect("clicked", self.load_button_callback)
        save_button.connect("clicked", self.save_button_callback)

        load_save_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        load_save_box.pack_start(load_button, True, True, 0)
        load_save_box.pack_start(save_button, True, True, 0)
        load_save_box.props.margin = 8

        self.get_content_area().pack_start(load_save_box, False, False, 0)
        self.get_content_area().pack_start(Gtk.Separator(), False, False, 4)
        self.get_content_area().pack_end(scrolled_tree_views, True, True, 0)

        self.get_content_area().show_all()
        
        self.set_default_size(400, 600)

    def load_button_callback(self, button):
        new_patch = self.load_patch_via_file_dialog()
        if new_patch:
            self.load_patch(new_patch)

    def save_button_callback(self, button):
        new_patch = self.export_patch()
        self.save_patch_via_file_dialog(new_patch)

    def load_patch(self, patch):
        self.key_state_list_view.reset_patch()
        self.key_press_list_view.reset_patch()
        self.key_release_list_view.reset_patch()
        self.axis_position_list_view.reset_patch()
        self.axis_raw_list_view.reset_patch()

        if "key_states" in patch:
            self.key_state_list_view.add_patch(patch["key_states"])

        if "key_presses" in patch:
            self.key_press_list_view.add_patch(patch["key_presses"])

        if "key_releases" in patch:
            self.key_release_list_view.add_patch(patch["key_releases"])

        if "axis_positions" in patch:
            self.axis_position_list_view.add_patch(patch["axis_positions"])

        if "axis_raw_positions" in patch:
            self.axis_raw_list_view.add_patch(patch["axis_raw_positions"])

        # workaround for weird Gtk behavior (Gtk / GI bug?)
        self.key_state_list_view.refresh_model()
        self.key_press_list_view.refresh_model()
        self.key_release_list_view.refresh_model()
        self.axis_position_list_view.refresh_model()
        self.axis_raw_list_view.refresh_model()

    def export_patch(self):
        patch = {}

        key_states = self.key_state_list_view.get_patch()
        key_presses = self.key_press_list_view.get_patch()
        key_releases = self.key_release_list_view.get_patch()
        axis_positions = self.axis_position_list_view.get_patch()
        axis_raw_positions = self.axis_raw_list_view.get_patch()

        if len(key_states) > 0:
            patch["key_states"] = key_states

        if len(key_presses) > 0:
            patch["key_presses"] = key_presses

        if len(key_releases) > 0:
            patch["key_releases"] = key_releases

        if len(axis_positions) > 0:
            patch["axis_positions"] = axis_positions

        if len(axis_raw_positions) > 0:
            patch["axis_raw_positions"] = axis_raw_positions

        return patch

    @staticmethod
    def load_patch_from_file(filename):
        with open(filename, "r") as file:
            return json.load(file)

    @staticmethod
    def save_patch_to_file(patch, filename):
        with open(filename, "w") as file:
            json.dump(patch, file)

    def load_patch_via_file_dialog(self):   
        dialog = Gtk.FileChooserDialog(
            title="Open patch...", parent=self, action=Gtk.FileChooserAction.OPEN
        )
        dialog.add_buttons(
            Gtk.STOCK_CANCEL,
            Gtk.ResponseType.CANCEL,
            Gtk.STOCK_OPEN,
            Gtk.ResponseType.OK,
        )

        filter_text = Gtk.FileFilter()
        filter_text.set_name("JSON files")
        filter_text.add_mime_type("application/json")
        dialog.add_filter(filter_text)

        response = dialog.run()
        if response == Gtk.ResponseType.OK:
            filename = dialog.get_filename()
            patch = self.load_patch_from_file(filename)
        else:
            patch = None
        dialog.destroy()

        return patch

    def save_patch_via_file_dialog(self, patch):
        dialog = Gtk.FileChooserDialog(
            title="Save patch...", parent=self, action=Gtk.FileChooserAction.SAVE
        )
        dialog.add_buttons(
            Gtk.STOCK_CANCEL,
            Gtk.ResponseType.CANCEL,
            Gtk.STOCK_SAVE,
            Gtk.ResponseType.OK,
        )

        dialog.set_do_overwrite_confirmation(True)
        dialog.set_modal(True)

        dialog.set_current_name("Patch.json")

        filter_text = Gtk.FileFilter()
        filter_text.set_name("JSON files")
        filter_text.add_mime_type("application/json")
        dialog.add_filter(filter_text)

        response = dialog.run()
        if response == Gtk.ResponseType.OK:
            filename = dialog.get_filename()
            self.save_patch_to_file(patch, filename)
        
        dialog.destroy()


    def run(self):
        if self.destroyed:
            raise RuntimeError("Attempt to run EvdevAxisChooserDialog twice")

        self.load_patch(self.old_patch)

        response = super().run()

        patch = self.old_patch
        if response == Gtk.ResponseType.OK:
            patch = self.export_patch()

        self.destroy()
        self.destroyed = True

        return patch
