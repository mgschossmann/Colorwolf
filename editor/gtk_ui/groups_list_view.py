from gi.repository import Gtk

from .gtk_models.groups_treemodel import GroupsTreeModel
from .gtk_models.group_io_ports_model import PortsTreeModel
from .tree_editor import GenericTreeEditor
from .menu_location_chooser_dialog import MenuLocationChooserDialog

class GroupsListView(Gtk.Box):
    def __init__(self, pipeline, graph_view):
        super().__init__(orientation=Gtk.Orientation.VERTICAL)

        self.pipeline = pipeline
        self.graph_view = graph_view

        self.current_graph = None

        self.groups_model = GroupsTreeModel(
            pipeline=self.pipeline,
            graph_view=self.graph_view
        )

        self.inputs_model = PortsTreeModel(
            group=None,
            direction="inputs",
            graph_view=self.graph_view
        )

        self.outputs_model = PortsTreeModel(
            group=None,
            direction="outputs",
            graph_view=self.graph_view
        )

        edit_image = Gtk.Image.new_from_icon_name("gtk-edit", Gtk.IconSize.BUTTON)
        edit_image.show()
        edit_column_props = {
            "widget": edit_image,
            "alignment": 0.5,
            "expand": False
        }

        self.groups_tree_editor = GenericTreeEditor(self.groups_model)
        self.groups_tree_editor.add_text_column("Name", 0, self.groups_model.set_name, properties={"expand": True})
        self.groups_tree_editor.add_boolean_column("Show in Editor", 1, self.groups_model.show_group, radio=True, properties=edit_column_props)
        self.groups_tree_editor.add_icon_column("Error", 2)


        shown_in_menu_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        shown_in_menu_box.props.margin = 8
        shown_in_menu_box.props.spacing = 8

        self.shown_in_menu_check_button = Gtk.CheckButton.new_with_label("Show in menu")
        self.menu_location_button = Gtk.Button.new_with_label("menu location...")

        shown_in_menu_box.pack_start(self.shown_in_menu_check_button, True, True, 0)
        shown_in_menu_box.pack_end(self.menu_location_button, True, True, 0)


        self.inputs_list_editor = GenericTreeEditor(self.inputs_model)
        self.inputs_list_editor.add_text_column("Name", 0, self.inputs_model.set_name, properties={"expand": True})

        self.outputs_list_editor = GenericTreeEditor(self.outputs_model)
        self.outputs_list_editor.add_text_column("Name", 0, self.outputs_model.set_name, properties={"expand": True})


        self.group_io_editor = Gtk.Notebook()
        self.group_io_editor.append_page(self.inputs_list_editor, Gtk.Label(label="Inputs"))
        self.group_io_editor.append_page(self.outputs_list_editor, Gtk.Label(label="Outputs"))

        self.pack_start(self.groups_tree_editor, True, True, 0)
        self.pack_start(shown_in_menu_box, False, True, 0)
        self.pack_start(self.group_io_editor, True, True, 0)

        self.shown_in_menu_check_button.connect("toggled", self.callback_shown_in_menu_toggled)
        self.menu_location_button.connect("clicked", self.callback_menu_location_selected)

    def set_pipeline(self, pipeline):
        self.pipeline = pipeline
        self.groups_model.set_pipeline(pipeline)

    def _set_sensitive(self, sensitive):
        self.inputs_list_editor.set_sensitive(sensitive)
        self.outputs_list_editor.set_sensitive(sensitive)
        self.shown_in_menu_check_button.set_sensitive(sensitive)
        self.menu_location_button.set_sensitive(sensitive)

    def notify_different_graph_shown(self, previous_graph, new_graph, is_editable):
        self.groups_model.notify_different_graph_shown(previous_graph, new_graph)
        self.current_graph = new_graph

        if new_graph and new_graph.is_group():
            self.inputs_model.set_group(new_graph)
            self.outputs_model.set_group(new_graph)
            self.shown_in_menu_check_button.set_active(new_graph.shown_in_menu)
            self._set_sensitive(is_editable)
        else:
            self.inputs_model.set_group(None)
            self.outputs_model.set_group(None)
            self.shown_in_menu_check_button.set_active(False)
            self._set_sensitive(False)

    def callback_shown_in_menu_toggled(self, toggle_button):
        if self.current_graph and self.current_graph.is_group():
            old_value = self.current_graph.shown_in_menu
            new_value = toggle_button.get_active()
            if old_value != new_value:
                self.current_graph.set_shown_in_menu(new_value)
                self.graph_view.update_append_menu()
        
    def callback_menu_location_selected(self, _button):
        window = self.get_ancestor(Gtk.Window)
        model = Gtk.TreeStore(str)
        self.graph_view.fill_menu_location_treestore(model)
        dialog = MenuLocationChooserDialog(window, self.current_graph.menu_location, model)
        location = dialog.run()
        if location is not None:
            self.current_graph.set_menu_location(location)
            self.graph_view.update_append_menu()
            self.shown_in_menu_check_button.set_active(True)