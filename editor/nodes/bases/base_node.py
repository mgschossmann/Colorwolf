from editor import uiconstants
from editor.gtk_ui import node_widgets

from common import mutable
from common import model

from editor.node_elements import NodeInput
from editor.node_elements import NodeOutput
from editor.node_elements import NodeState
from editor.node_elements import NodeFeedback
from editor.node_elements import NodeTextDisplay
from editor.node_elements import NodeColorDisplay
from editor.node_elements import Connection
from editor import values

from editor.recorded_object import RecordedObject, recordedmethod

class BaseNode(model.BaseNode, RecordedObject):
    node_input_class = NodeInput
    node_output_class = NodeOutput
    node_state_class = NodeState
    node_feedback_class = NodeFeedback
    node_text_display_class = NodeTextDisplay
    node_color_display_class = NodeColorDisplay
    all_datatypes_by_id = values.all_datatypes_by_id

    def __init__(self, x, y):
        super().__init__(x, y, initialize=False)
        self.displays = []
        self.widgets = []
        self.shown_position = mutable.Position(x, y)

        self.selected = False
        
        self.child_type = node_widgets.IwidgetContainer

        self.instances_with_error = set()
        self.instances_with_variable_conflict = set()
        self.deduction_error_state = False
        self.variable_conflict_state = False
        
        self.border_color = uiconstants.node_border_color
        self.background_color = uiconstants.node_background_color
        self.title_color = uiconstants.node_title_text_color
        self.title_font_size = uiconstants.node_title_font_size
        self.title_padding = uiconstants.node_title_padding
        self.handle_padding = uiconstants.node_handle_padding
        self.handle_radius = uiconstants.node_handle_radius
        self.handle_sensitivity_radius = uiconstants.node_handle_sensitivity_radius
        self.border_thickness = uiconstants.node_border_thickness
        self._dsinfo = {
            "node_widget.position": "shown_position",
            "node_widget.handle_radius": "handle_radius",
            "node_widget.handle_sensitivity_radius": "handle_sensitivity_radius",
            "widget_list.child_list": "widgets",
            "widget_list.child_type": "child_type",
            "border.color": "border_color",
            "border.line_thickness": "border_thickness",
            "background.color": "background_color",
            "title_background.color": "border_color",
            "title_label.text": "title",
            "title_label.font_size": "title_font_size",
            "title_label.color": "title_color",
            "title_padding.child_padding": "title_padding",
            "handle_padding.child_padding": "handle_padding"
          }

        self.initialize()

    def get_recorder(self):
        if self.graph is not None:
            return self.graph.get_recorder()

    def serialize_tree_position(self):
        return (*self.graph.serialize_tree_position(), "node", self.graph.nodes.index(self))

    @recordedmethod(only_if_true=True)
    def set_position(self, position: mutable.Position):
        return super().set_position(position)

    def rebuild_iwidgets(self):
        self.widgets = []
        for e in self.inputs:
            self.widgets.append(e.create_iwidget())
        for e in self.outputs:
            self.widgets.append(e.create_iwidget())
        for e in self.displays:
            self.widgets.append(e.create_iwidget())

    def get_input_connections(self):
        connections = []
        for i in self.inputs:
            if i.connected and not i.connection_hidden:
                new_connection = Connection(i.source, i)
                i.connection = new_connection
                i.update_connection_color()
                connections.append(new_connection)
        return connections

    def update_displayed_constness(self, graph_instance):
        redraw_requests = [output.update_displayed_constness(graph_instance) for output in self.outputs]
        return any(redraw_requests)

    def select(self):
        self.selected = True
        if self not in self.graph.selected_nodes: 
            self.graph.selected_nodes.append(self)
        self.update_border_color()

    def deselect(self):
        self.selected = False
        self.graph.selected_nodes.remove(self)
        self.update_border_color()

    def set_deduction_error_state(self, graph_instance, error_state):
        if error_state:
            self.instances_with_error.add(graph_instance)
        else:
            if graph_instance in self.instances_with_error:
                self.instances_with_error.remove(graph_instance)
        self._update_deduction_error_state()

    def _update_deduction_error_state(self):
        new_deduction_error_state = len(self.instances_with_error) > 0
        if self.deduction_error_state != new_deduction_error_state:
            self.deduction_error_state = new_deduction_error_state
            self.update_border_color()

    def set_variable_conflict_state(self, graph_instance, error_state):
        if error_state:
            self.instances_with_variable_conflict.add(graph_instance)
        else:
            if graph_instance in self.instances_with_variable_conflict:
                self.instances_with_variable_conflict.remove(graph_instance)
        self._update_variable_conflict_state()

    def _update_variable_conflict_state(self):
        new_variable_conflict_state = len(self.instances_with_variable_conflict) > 0
        if self.variable_conflict_state != new_variable_conflict_state:
            self.variable_conflict_state = new_variable_conflict_state
            self.update_border_color()

    def update_border_color(self):
        if self.deduction_error_state or self.variable_conflict_state:
            if self.selected:
                self.border_color = uiconstants.node_border_color_error_selected
            else:
                self.border_color = uiconstants.node_border_color_error
        else:
            if self.selected:
                self.border_color = uiconstants.node_border_color_selected
            else:
                self.border_color = uiconstants.node_border_color
        self.graph.redraw()

    def contains_static_displays(self, graph_instance):
        return False

    def contains_dynamic_displays(self, graph_instance):
        return False

    def update_static_displays(self, graph_instance):
        """
            returns whether a redraw is needed
        """
        return False

    def update_dynamic_displays(self, graph_instance, feedback_buffers):
        """
            returns whether a redraw is needed
        """
        return False

    def add_text_display(self, title, default_text, *args, position=None):
        if position is None:
            position = len(self.displays)
        position = max(0, min(len(self.displays), position))
        new_display = NodeTextDisplay(self, title, default_text, *args)
        self.displays.insert(position, new_display)

    def add_color_display(self, title, default_colors, *args, position=None):
        if position is None:
            position = len(self.displays)
        position = max(0, min(len(self.displays), position))
        new_display = NodeColorDisplay(self, title, default_colors, *args)
        self.displays.insert(position, new_display)

    def remove_display(self, position):
        self.displays.pop(position)

    def clone(self):
        new_node = super().clone()
        new_node.rebuild_iwidgets()
        return new_node

    def deregister(self):
        pass

    def deregister_graph_instances_within_node_or_step(self, node):
        for input in self.inputs:
            input.deregister_graph_instances_within_node_or_step(node)
        for output in self.outputs:
            output.deregister_graph_instances_within_node_or_step(node)
        for feedback in self.feedbacks:
            feedback.deregister_graph_instances_within_node_or_step(node)
        self.instances_with_error = {instance for instance in self.instances_with_error if not instance.is_within_node_or_step(node)}
        self._update_deduction_error_state()
        self.instances_with_variable_conflict = {instance for instance in self.instances_with_variable_conflict if not instance.is_within_node_or_step(node)}
        self._update_variable_conflict_state()

    def dispatch_compilation_feedback(self, node_feedback):
        input_compilation_feeback, = node_feedback
        inputs_by_permanent_id = {input.permanent_input_id: input for input in self.inputs}

        for permanent_input_id, *input_feedback in input_compilation_feeback:
            if permanent_input_id in inputs_by_permanent_id:
                input = inputs_by_permanent_id[permanent_input_id]
                input.dispatch_compilation_feedback(input_feedback)


    def dispatch_compilation_feedback_for_instance(self, node_feedback, graph_instance):
        input_compilation_feeback, output_compilation_feeback, feedback_compilation_feeback, deduction_error_state, variable_conflict_state = node_feedback

        inputs_by_permanent_id = {input.permanent_input_id: input for input in self.inputs}
        outputs_by_permanent_id = {output.permanent_output_id: output for output in self.outputs}
        feedbacks_by_permanent_id = {feedback.permanent_feedback_id: feedback for feedback in self.feedbacks}

        self.set_deduction_error_state(graph_instance, deduction_error_state)
        self.set_variable_conflict_state(graph_instance, variable_conflict_state)

        for permanent_input_id, *input_feedback in input_compilation_feeback:
            if permanent_input_id in inputs_by_permanent_id:
                input = inputs_by_permanent_id[permanent_input_id]
                input.dispatch_compilation_feedback_for_instance(input_feedback, graph_instance)

        for permanent_output_id, *output_feedback in output_compilation_feeback:
            if permanent_output_id in outputs_by_permanent_id:
                output = outputs_by_permanent_id[permanent_output_id]
                output.dispatch_compilation_feedback_for_instance(output_feedback, graph_instance)

        for permanent_feedback_id, *feedback_feedback in feedback_compilation_feeback:
            if permanent_feedback_id in feedbacks_by_permanent_id:
                feedback = feedbacks_by_permanent_id[permanent_feedback_id]
                feedback.dispatch_compilation_feedback_for_instance(feedback_feedback, graph_instance)

    def set_inputs_from_description(self, inputs_descriptions, nodes_list, variables_map):
        super().set_inputs_from_description(inputs_descriptions, nodes_list, variables_map)
        self.rebuild_iwidgets()
