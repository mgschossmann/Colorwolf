from editor import iwidgets
from editor import uiconstants
from editor.graph_instance import GraphInstance

from common import model
from common import mutable

from editor.recorded_object import RecordedObject, recordedmethod


class NodeOutput(model.NodeOutput):
    def __init__(self, parent, title, datatype):
        super().__init__(parent, title, datatype)
        self.compilation_feedback = {}
        self.displayed_constness = False

    def serialize_tree_position(self):
        return (*self.parent.serialize_tree_position(), "output", self.parent.outputs.index(self))

    def create_iwidget(self):
        self.iwidget = iwidgets.LabelIwidget("output", self, False)
        return self.iwidget

    def dispatch_compilation_feedback_for_instance(self, output_feedback, graph_instance):
        self.compilation_feedback[graph_instance] = output_feedback

    def deregister_graph_instances_within_node_or_step(self, node):
        self.compilation_feedback = {
            graph_instance: feedback
            for graph_instance, feedback in self.compilation_feedback.items()
            if not graph_instance.is_within_node_or_step(node)
        }

    def update_displayed_constness(self, graph_instance):
        if graph_instance in self.compilation_feedback:
            displayed_constness, _, _ = self.compilation_feedback[graph_instance]
        else:
            displayed_constness = False
        if self.displayed_constness != displayed_constness:
            self.displayed_constness = displayed_constness
            return True
        return False


class NodeInput(model.NodeInput, RecordedObject):
    def __init__(self, parent, title, datatype, *args, requires_const=False):
        super().__init__(parent, title, datatype, *args, requires_const=requires_const)
        self.link_variable_name()
        self.compilation_feedback = {}

    def get_recorder(self):
        return self.parent.get_recorder()

    def serialize_tree_position(self):
        return (*self.parent.serialize_tree_position(), "input", self.parent.inputs.index(self))

    @recordedmethod
    def set_static(self):
        super().set_static()
        self.parent.rebuild_iwidgets()
        self.parent.graph.update_iwidget_sidebar(node=self.parent)

        if self.parent.graph is not None and self.parent.graph.pipeline is not None:
            self.parent.graph.pipeline.set_unsaved_changes(True)
    
    @recordedmethod
    def set_static_value(self, new_value: model.values.BaseValue, temporary: bool = False):
        self.unlink_variable_name()
        super().set_static_value(new_value, temporary)
        self.link_variable_name()
        self.parent.graph.redraw()
        if not temporary:
            if self.parent.graph is not None and self.parent.graph.pipeline is not None:
                self.parent.graph.pipeline.set_unsaved_changes(True)

    def link_variable_name(self):
        if not self.connected:
            if self.value.type_id == model.values.DatatypeId.VARIABLE_REFERENCE:
                self.value.notify_name_changed = self.redraw_parent_graph

    def unlink_variable_name(self):
        if self.value.type_id == model.values.DatatypeId.VARIABLE_REFERENCE:
            self.value.notify_name_changed = lambda: None

    def redraw_parent_graph(self):
        self.parent.graph.redraw()

    @recordedmethod(reference_parameters={"graph_instance"})
    def increment_event_counter(self, graph_instance: GraphInstance):
        return super().increment_event_counter(graph_instance)

    @recordedmethod(reference_parameters={"source"})
    def connect(self, source: NodeOutput):
        super().connect(source)
        self.parent.rebuild_iwidgets()
        self.parent.graph.update_iwidget_sidebar(node=self.parent)

        if self.parent.graph is not None and self.parent.graph.pipeline is not None:
            self.parent.graph.pipeline.set_unsaved_changes(True)
    
    def create_iwidget(self):
        if self.connected:
            iwidget_type = iwidgets.LabelIwidget
        else:
            if self._datatype.type_id == model.values.DatatypeId.EVENT:
                iwidget_type = iwidgets.LabelIwidget
            elif self._datatype.type_id == model.values.DatatypeId.EMPTY:
                iwidget_type = iwidgets.LabelIwidget
            elif self._datatype.type_id == model.values.DatatypeId.RGB_COLOR:
                iwidget_type = iwidgets.LabelWithColorValueIwidget
            else:
                iwidget_type = iwidgets.LabelWithTextualValueIwidget
        self.link_variable_name()
        self.iwidget = iwidget_type("input", self, self.requires_const)
        return self.iwidget

    def update_connection_color(self):
        if self.connection is not None:
            if self.recursive:
                self.connection.color = uiconstants.connection_color_error
                self.connection.thickness = uiconstants.connection_thickness_error
            else:
                self.connection.color = uiconstants.connection_color
                self.connection.thickness = uiconstants.connection_thickness

    def dispatch_compilation_feedback(self, input_feedback):
        recursive, = input_feedback
        if self.recursive != recursive:
            self.recursive = recursive
            self.update_connection_color()
            self.parent.graph.redraw()

    def dispatch_compilation_feedback_for_instance(self, input_feedback, graph_instance):
        self.compilation_feedback[graph_instance] = input_feedback

    def deregister_graph_instances_within_node_or_step(self, node):
        self.compilation_feedback = {
            graph_instance: feedback
            for graph_instance, feedback in self.compilation_feedback.items()
            if not graph_instance.is_within_node_or_step(node)
        }


class NodeState(model.NodeState):
    pass


class NodeFeedback(model.NodeFeedback):
    def __init__(self, parent, title, datatype):
        super().__init__(parent, title, datatype)
        self.compilation_feedback = {}

    def dispatch_compilation_feedback_for_instance(self, feedback_feedback, graph_instance):
        self.compilation_feedback[graph_instance] = feedback_feedback

    def deregister_graph_instances_within_node_or_step(self, node):
        self.compilation_feedback = {
            graph_instance: feedback
            for graph_instance, feedback in self.compilation_feedback.items()
            if not graph_instance.is_within_node_or_step(node)
        }

    def get_constness(self, graph_instance):
        if graph_instance not in self.compilation_feedback:
            return False
        return self.compilation_feedback[graph_instance][0]


class NodeTextDisplay:
    def __init__(self, parent, title, default_text):
        self.title = mutable.Mutable(title)
        self.parent = parent
        self.default_text = default_text
        self.text = mutable.Mutable(self.default_text)

    def clone(self, parent=None):
        if parent is None:
            parent = self.parent
        new_display = self.__class__(parent, self.title.value, self.default_text)

        return new_display

    def set_text(self, text):
        self.text.value = text

    def create_iwidget(self):
        self.iwidget = iwidgets.LabelIwidget("display", self, False)
        return self.iwidget

class NodeColorDisplay:
    def __init__(self, parent, title, default_colors):
        self.title = mutable.Mutable(title)
        self.parent = parent
        self.default_colors = default_colors
        self.set_colors(default_colors)

    def clone(self, parent=None):
        if parent is None:
            parent = self.parent
        new_display = self.__class__(parent, self.title.value, self.default_colors)

        return new_display

    def set_colors(self, colors):
        self.colors = [mutable.Color(c.red, c.green, c.blue, 1.0) for c in colors]

    def create_iwidget(self):
        self.iwidget = iwidgets.ColorDisplayIwidget("display", self, False)
        return self.iwidget


class Connection():
    def __init__(self, output, input):
        self.output = output
        self.input = input
        
        self.color = uiconstants.connection_color
        self.thickness = uiconstants.connection_thickness
        self._dsinfo = {
            "connection_widget.output": "output",
            "connection_widget.input": "input",
            "connection_widget.color": "color",
            "connection_widget.thickness": "thickness"
        }