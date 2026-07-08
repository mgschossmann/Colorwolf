from gi.repository import Gtk
from gi.repository import GObject

from editor import values
from common import model

class VariableWrapper(GObject.GObject):
    def __init__(self, variable):
        super().__init__()
        self.variable = variable


class DatatypeWrapper(GObject.GObject):
    def __init__(self, datatype):
        super().__init__()
        self.datatype = datatype

class VariablesView(Gtk.Box):
    def __init__(self, pipeline, editor_ui):

        super().__init__(orientation=Gtk.Orientation.VERTICAL)
        self.editor_ui = editor_ui

        # model: name, datatype.name, input_path, output_path, variable_wrapper
        self.model = Gtk.ListStore(str, str, str, str, int, VariableWrapper)

        self.sorted_model = Gtk.TreeModelSort(model=self.model)
        self.sorted_model.set_sort_column_id(0, Gtk.SortType.ASCENDING)

        available_types_model = Gtk.ListStore(str, DatatypeWrapper)

        for datatype in values.runtime_datatypes:
            available_types_model.append([datatype.name, DatatypeWrapper(datatype)])

        tree_view = Gtk.TreeView(model=self.sorted_model)
        tree_view.set_search_column(-1)
        
        self.selection = tree_view.get_selection()
        self.selection.set_mode(Gtk.SelectionMode.SINGLE)

        variable_name_renderer = Gtk.CellRendererText()
        variable_name_renderer.connect("edited", self.callback_name_edited)
        variable_name_renderer.set_property("editable", True)
        variable_name_column = Gtk.TreeViewColumn("Name", variable_name_renderer, text=0)
        variable_name_column.props.expand = True
        tree_view.append_column(variable_name_column)


        variable_type_renderer = Gtk.CellRendererCombo(model=available_types_model)
        variable_type_renderer.connect("edited", self.callback_type_edited)
        variable_type_renderer.set_property("text-column", 0)
        variable_type_renderer.set_property("editable", True)
        variable_type_renderer.set_property("has-entry", False)
        tree_view.append_column(Gtk.TreeViewColumn("Type", variable_type_renderer, text=1))


        input_path_renderer = Gtk.CellRendererText()
        input_path_renderer.connect("edited", self.callback_input_path_edited)
        input_path_renderer.set_property("editable", True)
        tree_view.append_column(Gtk.TreeViewColumn("Input Path", input_path_renderer, text=2))

        output_path_renderer = Gtk.CellRendererText()
        output_path_renderer.connect("edited", self.callback_output_path_edited)
        output_path_renderer.set_property("editable", True)
        tree_view.append_column(Gtk.TreeViewColumn("Output Path", output_path_renderer, text=3))

        length_renderer = Gtk.CellRendererText()
        length_renderer.connect("edited", self.callback_length_edited)
        length_renderer.set_property("editable", True)
        tree_view.append_column(Gtk.TreeViewColumn("Length", length_renderer, text=4))

        

        tool_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        tool_box.props.margin = 8
        tool_box.props.spacing = 8
        

        button_add = Gtk.Button.new_from_icon_name("gtk-add", Gtk.IconSize.BUTTON)
        button_remove = Gtk.Button.new_from_icon_name("gtk-remove", Gtk.IconSize.BUTTON)

        button_add.connect("clicked", self.callback_button_add)
        button_remove.connect("clicked", self.callback_button_remove)

        tool_box.pack_start(button_add, True, True, 0)
        tool_box.pack_start(button_remove, True, True, 0)

        scrolled_tree_view = Gtk.ScrolledWindow()
        scrolled_tree_view.add(tree_view)

        self.pack_start(scrolled_tree_view, True, True, 0)
        self.pack_end(tool_box, False, True, 0)

        self.set_pipeline(pipeline)

    def set_pipeline(self, pipeline):
        self.pipeline = pipeline
        
        self.model.clear()

        if self.pipeline is not None:
            for variable in self.pipeline.variables:
                self.model.append([variable.name.value, variable.datatype.name, variable.input_path, variable.output_path, variable.length, VariableWrapper(variable)])

    def callback_name_edited(self, cell_renderer_text, path, new_text):
        iter = self.sorted_model.convert_iter_to_child_iter(self.sorted_model.get_iter_from_string(path))
        self.model.set_value(iter, 0, new_text)
        self.model.get_value(iter, 5).variable.set_name(new_text)

    def callback_type_edited(self, cell_renderer_text, path, new_text):
        if new_text in values.name_to_runtime_datatype_id.keys():
            iter = self.sorted_model.convert_iter_to_child_iter(self.sorted_model.get_iter_from_string(path))
            self.model.set_value(iter, 1, new_text)
            self.model.get_value(iter, 5).variable.set_datatype(values.name_to_runtime_datatype_id[new_text])

    def callback_input_path_edited(self, cell_renderer_text, path, new_text):
        iter = self.sorted_model.convert_iter_to_child_iter(self.sorted_model.get_iter_from_string(path))
        self.model.set_value(iter, 2, new_text)
        self.model.get_value(iter, 5).variable.set_input_path(new_text)

    def callback_output_path_edited(self, cell_renderer_text, path, new_text):
        iter = self.sorted_model.convert_iter_to_child_iter(self.sorted_model.get_iter_from_string(path))
        self.model.set_value(iter, 3, new_text)
        self.model.get_value(iter, 5).variable.set_output_path(new_text)

    def callback_length_edited(self, cell_renderer_text, path, new_text):
        iter = self.sorted_model.convert_iter_to_child_iter(self.sorted_model.get_iter_from_string(path))
        try:
            new_int = int(new_text)
        except ValueError:
            return
        if new_int < 0:
            return
        self.model.set_value(iter, 4, new_int)
        self.model.get_value(iter, 5).variable.set_length(new_int)

    def callback_button_add(self, button):
        if self.pipeline is not None:
            initial_name = "unnamed variable"
            initial_datatype_id = model.values.DatatypeId.FLOAT
            var = self.pipeline.add_variable(initial_name, initial_datatype_id)
            self.model.append([var.name.value, var.datatype.name, var.input_path, var.output_path, var.length, VariableWrapper(var)])

    def callback_button_remove(self, button):
        if self.pipeline is not None:
            model, iter_sorted = self.selection.get_selected()
            if iter_sorted is not None:
                iter = self.sorted_model.convert_iter_to_child_iter(iter_sorted)
                self.pipeline.remove_variable(self.model.get_value(iter, 5).variable)
                self.model.remove(iter)
