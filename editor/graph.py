from collections.abc import Callable
import functools

from editor.gtk_ui import node_widgets
from editor import uiconstants

from common import model

from editor import values
from editor.nodes import BaseNode

from editor.recorded_object import RecordedObject, recordedmethod

class Graph(model.Graph, RecordedObject):
    all_datatypes = values
    base_node = BaseNode

    def __init__(self):
        super().__init__()
        self.connections = []
        self.selected_nodes = []

        self.graph_views = set()

        self._node_child_type = node_widgets.NodeWidget
        self._connection_child_type = node_widgets.ConnectionWidget
        self._graph = self
        self._background_color = uiconstants.graph_background_color
        self._fraction_line_color = uiconstants.graph_fraction_line_color
        self._unit_line_color = uiconstants.graph_unit_line_color
        self._axis_color = uiconstants.graph_axis_color
        self._divisions = uiconstants.graph_divisions
        self._color = uiconstants.connection_color
        self._thickness = uiconstants.connection_thickness
        self._dsinfo = {
            "graph_widget.graph": "_graph",
            "node_container.child_list": "nodes",
            "node_container.child_type": "_node_child_type",
            "connection_container.child_list": "connections",
            "connection_container.child_type": "_connection_child_type",
            "background.background_color": "_background_color",
            "background.fraction_line_color": "_fraction_line_color",
            "background.unit_line_color": "_unit_line_color",
            "background.axis_color": "_axis_color",
            "background.divisions": "_divisions",
            "arising_connection_container.color": "_color",
            "arising_connection_container.thickness": "_thickness"
        }

    def get_recorder(self):
        return None

    def serialize_tree_position(self):
        return ()

    def redraw(self, rebuild=False):
        for graph_view in self.graph_views:
            if rebuild:
                graph_view.nodearea.rebuild_requested = True
            graph_view.nodearea.queue_draw()

    def update_iwidget_sidebar(self, node=None):
        for graph_view in self.graph_views:
            if node is None or node in self.selected_nodes:
                graph_view.left_sidebar.update_inputs()

    def update_input_connections(self):
        self.connections = []
        for n in self.nodes:
            self.connections += n.get_input_connections()

    def delete_node(self, node):
        super().delete_node(node)
        if node.is_group_output_node():
            if self.num_group_output_nodes == 0:
                for graph_view in self.graph_views:
                    graph_view.update_append_menu()

    @recordedmethod(reference_parameters={"nodes"})
    def delete_nodes(self, nodes: list[BaseNode]):
        return super().delete_nodes(nodes)

    def delete_selected_nodes(self):
        self.delete_nodes(self.selected_nodes)
        self.selected_nodes = []

        self.update_iwidget_sidebar(node=None)
        for graph_view in self.graph_views:
            graph_view.update_nodes_menu()
        self.redraw(rebuild=True)

    def deselect_nodes(self):
        for selected_node in self.selected_nodes.copy():
            selected_node.deselect()

    def select_nodes(self, nodes):
        for node in nodes:
            node.select()

    @recordedmethod(reference_parameters={"nodes"})
    def duplicate_nodes(self, nodes: list[BaseNode]):
        new_nodes = super().duplicate_nodes(nodes)
        self.redraw(rebuild=True)
        return new_nodes

    def append_node(self, node):
        super().append_node(node)
        if node.is_group_output_node():
            if self.num_group_output_nodes == 1:
                for graph_view in self.graph_views:
                    graph_view.update_append_menu()

    @recordedmethod
    def new_node(self, node_class: Callable[[float, float], BaseNode] | functools.partial, x: float, y: float):
        return super().new_node(node_class, x, y)

    @recordedmethod
    def merge_from(self, source: model.Graph):
        return super().merge_from(source)

    def update_static_displays(self, graph_instance):
        redraw_needed = False
        for node in self.nodes:
            if node.contains_static_displays(graph_instance):
                redraw_needed = node.update_static_displays(graph_instance) or redraw_needed
        return redraw_needed

    def update_dynamic_displays(self, graph_instance, feedback_buffers):
        if graph_instance.root is None or not graph_instance.root.is_step():
            return
        for permanent_step_id, *feedback_buffer in feedback_buffers:
            if permanent_step_id == graph_instance.root.permanent_step_id:
                redraw_needed = False
                for node in self.nodes:
                    if node.contains_dynamic_displays(graph_instance):
                        redraw_needed = node.update_dynamic_displays(graph_instance, feedback_buffer) or redraw_needed
                return redraw_needed
    
    def update_displayed_constness(self, graph_instance):
        redraw_requests = [node.update_displayed_constness(graph_instance) for node in self.nodes]
        return any(redraw_requests)

    def dispatch_compilation_feedback(self, feedback):
        node_compilation_feedback = feedback
        nodes_by_permanent_id = {node.permanent_node_id: node for node in self.nodes}

        for permanent_node_id, *node_feedback in node_compilation_feedback:
            if permanent_node_id in nodes_by_permanent_id:
                node = nodes_by_permanent_id[permanent_node_id]
                node.dispatch_compilation_feedback(node_feedback)

    def dispatch_compilation_feedback_for_instance(self, feedback, instance):
        node_compilation_feedback, group_instance_compilation_feedback = feedback
        nodes_by_permanent_id = {node.permanent_node_id: node for node in self.nodes}

        for permanent_node_id, *node_feedback in node_compilation_feedback:
            if permanent_node_id in nodes_by_permanent_id:
                node = nodes_by_permanent_id[permanent_node_id]
                node.dispatch_compilation_feedback_for_instance(node_feedback, instance)

        for permanent_node_id, *group_feedback in group_instance_compilation_feedback:
            if permanent_node_id in nodes_by_permanent_id:
                node = nodes_by_permanent_id[permanent_node_id]
                group = node.group
                group_instance = instance.open_group(node)
                group.dispatch_compilation_feedback_for_instance(group_feedback, group_instance)

    def update_group_dependencies_if_needed(self, update_ui=True):
        if super().update_group_dependencies_if_needed():
            if update_ui:
                for graph_view in self.graph_views:
                    graph_view.update_append_menu()

    def depends_on_graph(self, other):
        self.update_group_dependencies_if_needed(update_ui=False)
        return other in self.group_dependencies

    def register_graph_view(self, graph_view):
        self.graph_views.add(graph_view)

    def deregister_graph_view(self, graph_view):
        self.graph_views.remove(graph_view)