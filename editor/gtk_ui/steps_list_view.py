from gi.repository import Gtk

from .tree_editor import GenericTreeEditor
from .step_activation_view import StepActivationView

class StepsListView(Gtk.Box):
    def __init__(self, model, graph_view):
        super().__init__(orientation=Gtk.Orientation.VERTICAL)

        self.graph_view = graph_view
        self.model = model

        edit_image = Gtk.Image.new_from_icon_name("gtk-edit", Gtk.IconSize.BUTTON)
        edit_image.show()
        edit_column_props = {
            "widget": edit_image,
            "alignment": 0.5,
            "expand": False
        }

        self.steps_tree_editor = GenericTreeEditor(self.model)
        self.steps_tree_editor.add_text_column("Name", 0, self.model.set_name, properties={"expand": True})
        self.steps_tree_editor.add_boolean_column("Enabled", 1, self.model.toggle_enabled)
        self.steps_tree_editor.add_boolean_column("Show in Editor", 2, self.model.show_step, radio=True, properties=edit_column_props)
        self.steps_tree_editor.add_icon_column("Error", 3)


        self.activation_view = StepActivationView(self.graph_view)

        self.pack_start(self.steps_tree_editor, True, True, 0)
        self.pack_end(self.activation_view, False, True, 0)


    def set_current_graph(self, graph, is_editable):
        if graph.is_step():
            self.activation_view.set_current_graph(graph, is_editable)
        else:
            self.activation_view.set_current_graph(None, False)
