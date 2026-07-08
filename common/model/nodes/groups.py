from ..values import DatatypeId
from ..base_node import BaseNode


class GroupInstanceNode(BaseNode):
    node_class_id = 62
    node_classname = "Group Instance"

    def __init__(self, group, x, y):
        self.group = group
        super().__init__(x, y)
        self.title = group.name     # link titles

    @classmethod
    def is_group_instance_node(cls):
        return True

    def initialize(self):
        for input in self.group.inputs:
            if input.get_requires_const():
                self.add_const_input("", input.get_static_datatype(), *input.get_value_args())
            else:
                self.add_input("", input.get_static_datatype(), *input.get_value_args())
            self.inputs[-1].title = input.title     # link titles

        for output in self.group.outputs:
            self.add_output("", output.get_default_output_datatype())
            self.outputs[-1].title = output.title   # link titles

        self.group.instancing_nodes.append(self)

    def replace_group(self, new_group):
        self.group.instancing_nodes.remove(self)
        self.group = new_group
        self.group.instancing_nodes.append(self)
        self.title = new_group.name     # link titles
        for node_input, group_input in zip(self.inputs, new_group.inputs):
            node_input.title = group_input.title
            node_input.requires_const = group_input.get_requires_const()
            node_input._datatype = self.group.all_datatypes.all_datatypes_by_id[group_input.get_static_datatype()]
            node_input.value_args = group_input.get_value_args()

        for node_output, group_output in zip(self.outputs, new_group.outputs):
            node_output.title = group_output.title
            node_output._datatype = self.group.all_datatypes.all_datatypes_by_id[group_output.get_default_output_datatype()]

        self.graph.invalidate_group_dependencies()

    def deregister(self):
        self.group.instancing_nodes.remove(self)
        super().deregister()

    def generate_description(self, graph_nodes, *args, **kwargs):
        node_desc = super().generate_description(graph_nodes, *args, **kwargs)
        group_id = self.group.pipeline.groups.index(self.group)
        node_desc.update({"group_id": group_id})
        return node_desc

    def notify_input_added(self, position):
        input = self.group.inputs[position]

        if input.get_requires_const():
            self.add_const_input("", input.get_static_datatype(), *input.get_value_args(), position=position)
        else:
            self.add_input("", input.get_static_datatype(), *input.get_value_args(), position=position)
        self.inputs[position].title = input.title     # link titles

    def notify_output_added(self, position):
        output = self.group.outputs[position]

        self.add_output("", output.get_default_output_datatype(), position=position)
        self.outputs[position].title = output.title   # link titles

    def notify_input_removed(self, position):
        self.remove_input(position)

    def notify_output_removed(self, position):
        for node in self.graph.nodes:
            for input in node.inputs:
                if input.connected and input.source == self.outputs[position]:
                    input.set_static()

        self.remove_output(position)

    def notify_ports_reordered(self, direction, indices):
        self.reorder_ports(direction, indices)

    def calculate_group_dependencies(self, dependencies):
        self.group.calculate_group_dependencies(dependencies)


class GroupInputNode(BaseNode):
    node_class_id = 63
    node_classname = "Group Input"

    @classmethod
    def is_group_input_node(cls):
        return True

    def initialize(self):
        pass

    def set_graph(self, graph):
        super().set_graph(graph)
        if not self.graph.is_group():
            raise RuntimeError("GroupInputNodes can only be part of groups")

        for input in self.graph.inputs:
            self.add_output("", DatatypeId.FLOAT)
            self.outputs[-1].title = input.title    # links titles


class GroupOutputNode(BaseNode):
    node_class_id = 64
    node_classname = "Group Output"

    @classmethod
    def is_group_output_node(cls):
        return True

    def initialize(self):
        pass

    def set_graph(self, graph):
        super().set_graph(graph)

        for output in self.graph.outputs:
            self.add_input("", DatatypeId.FLOAT, 0)
            self.inputs[-1].title = output.title    # link titles
