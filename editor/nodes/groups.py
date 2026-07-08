from editor.base_node import BaseNode
from common import model


class GroupInstanceNode(model.nodes.GroupInstanceNode, BaseNode):
    def notify_input_added(self, position):
        super().notify_input_added(position)
        self.rebuild_iwidgets()
        self.graph.redraw(rebuild=True)

    def notify_output_added(self, position):
        super().notify_output_added(position)
        self.rebuild_iwidgets()
        self.graph.redraw(rebuild=True)

    def notify_input_removed(self, position):
        super().notify_input_removed(position)
        self.rebuild_iwidgets()
        self.graph.redraw(rebuild=True)

    def notify_output_removed(self, position):
        super().notify_output_removed(position)
        self.rebuild_iwidgets()
        self.graph.redraw(rebuild=True)

    def notify_ports_reordered(self, direction, indices):
        super().notify_ports_reordered(direction, indices)
        self.rebuild_iwidgets()
        self.graph.redraw(rebuild=True)

    def calculate_group_dependencies(self, dependencies):
        self.group.calculate_group_dependencies(dependencies)

    def deregister(self):
        super().deregister()
        self.group.deregister_graph_instances_within_node_or_step(self)

    def deregister_graph_instances_within_node_or_step(self, node):
        super().deregister_graph_instances_within_node_or_step(node)
        self.group.deregister_graph_instances_within_node_or_step(node)


class GroupInputNode(model.nodes.GroupInputNode, BaseNode):
    pass


class GroupOutputNode(model.nodes.GroupOutputNode, BaseNode):
    pass
