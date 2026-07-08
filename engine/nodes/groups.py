from engine import node_functions
from engine.group_instance import GroupInstance

from engine.base_node import BaseNode
from engine.node_instance import NodeInstance
from common import model


class GroupInstanceNode(model.nodes.GroupInstanceNode, BaseNode):
    def replace_group(self, new_group):
        super().replace_group(new_group)
        for instance in self.instances.copy().values():
            instance.group_instance.deregister()
            instance.deregister()

        for graph_instance in self.graph.instances:
            NodeInstance(graph_instance, self)

        self.graph.invalidate_topological_sorting()

    def init_instance(self, instance):
        super().init_instance(instance)
        instance.group_instance = GroupInstance(self.group, instance)

    def deregister(self):
        for instance in self.instances.values():
            instance.group_instance.deregister()
        super().deregister()

    def multi_instance_function(self, instance, context):
        instance.group_instance.execute(context)

    def multi_instance_const_function(self, instance, context):
        pass

    def collect_operations_for_instance(self, prog, instance):
        instance.group_instance.collect_operations(prog)

    def collect_states_for_instance(self, instance, result):
        instance.group_instance.collect_states(result)

    def collect_feedbacks_for_instance(self, instance, result):
        super().collect_feedbacks_for_instance(instance, result)
        instance.group_instance.collect_feedbacks(result)

    def get_modified_variables(self, instance, context):
        return instance.group_instance.modified_variables

    def notify_input_added(self, position):
        super().notify_input_added(position)
        self.generate_and_link_functions()

    def notify_output_added(self, position):
        super().notify_output_added(position)
        self.generate_and_link_functions()

    def notify_input_removed(self, position):
        super().notify_input_removed(position)
        self.generate_and_link_functions()

    def notify_output_removed(self, position):
        super().notify_output_removed(position)
        self.generate_and_link_functions()

    def notify_ports_reordered(self, direction, indices):
        super().notify_ports_reordered(direction, indices)
        self.generate_and_link_functions()

    def generate_functions(self):
        function = node_functions.GroupInstanceNodeFunction(self)
        self.functions = [function]
        function.sources = self.inputs[:]
        function.sinks = self.outputs[:]


class GroupInputNode(model.nodes.GroupInputNode, BaseNode):
    def set_graph(self, graph):
        super().set_graph(graph)
        self.generate_and_link_functions()

    def multi_instance_const_function(self, instance, context):
        for input, output in zip(instance.graph_instance.parent_node_instance.inputs, instance.outputs):
            if input.get_constness():
                for i in range(input.get_multiplicity()):
                    output.set_value(i, input.get_value(i))

    def multi_instance_function(self, instance, context):
        for input, output in zip(instance.graph_instance.parent_node_instance.inputs, instance.outputs):
            if not input.get_constness():
                for i in range(input.get_multiplicity()):
                    output.set_value(i, input.get_value(i))

    def collect_operations_for_instance(self, prog, instance):
        for input, output in zip(instance.graph_instance.parent_node_instance.inputs, instance.outputs):
            if not input.get_constness():
                output.set_nsvm_bundle(prog, input.get_nsvm_bundle(prog))

    def deduce_constnesses(self, instance, input_constnesses):
        if len(input_constnesses) != 0:
            raise ValueError("GroupInputNode.deduce_constnesses expects len(input_constnesses) = 0")
        return [input.get_constness() for input in instance.graph_instance.parent_node_instance.inputs]

    def set_constnesses(self, instance, input_constnesses, output_constnesses):
        for input, output in zip(instance.graph_instance.parent_node_instance.inputs, instance.outputs):
            output.set_constness(input.get_constness())

    def deduce_multiplicities(self, instance, input_multiplicities):
        if len(input_multiplicities) != 0:
            raise ValueError("GroupInputNode.deduce_multiplicities expects len(input_multiplicities) = 1")
        return [input.get_multiplicity() for input in instance.graph_instance.parent_node_instance.inputs]

    def set_multiplicities(self, instance, input_multiplicities, output_multiplicities):
        for input, output in zip(instance.graph_instance.parent_node_instance.inputs, instance.outputs):
            output.set_multiplicity(input.get_multiplicity())

    def deduce_datatypes(self, instance, input_datatypes):
        if len(input_datatypes) != 0:
            raise ValueError("GroupInputNode.deduce_datatypes expects len(input_datatypes) = 1")
        return [input.get_effective_datatype() for input in instance.graph_instance.parent_node_instance.inputs]

    def set_datatypes(self, instance, input_datatypes, output_datatypes):
        for input, output in zip(instance.graph_instance.parent_node_instance.inputs, instance.outputs):
            output.set_datatype(input.get_effective_datatype())


class GroupOutputNode(model.nodes.GroupOutputNode, BaseNode):
    def set_graph(self, graph):
        super().set_graph(graph)
        self.generate_and_link_functions()

    def multi_instance_const_function(self, instance, context):
        for input, output in zip(instance.inputs, instance.graph_instance.parent_node_instance.outputs):
            if input.get_constness():
                for i in range(input.get_multiplicity()):
                    output.set_value(i, input.get_value(i))

    def multi_instance_function(self, instance, context):
        for input, output in zip(instance.inputs, instance.graph_instance.parent_node_instance.outputs):
            if not input.get_constness():
                for i in range(input.get_multiplicity()):
                    output.set_value(i, input.get_value(i))

    def collect_operations_for_instance(self, prog, instance):
        for input, output in zip(instance.inputs, instance.graph_instance.parent_node_instance.outputs):
            if not input.get_constness():
                output.set_nsvm_bundle(prog, input.get_nsvm_bundle(prog))

    def deduce_constnesses(self, instance, input_constnesses):
        if len(input_constnesses) != len(self.inputs):
            raise ValueError("GroupOutputNode.deduce_constnesses expects len(input_constnesses) = len(self.inputs)")
        return []

    def set_constnesses(self, instance, input_constnesses, output_constnesses):
        for input, output in zip(instance.inputs, instance.graph_instance.parent_node_instance.outputs):
            output.set_constness(input.get_constness())

    def deduce_multiplicities(self, instance, input_multiplicities):
        if len(input_multiplicities) != len(self.inputs):
            raise ValueError("GroupOutputNode.deduce_multiplicities expects len(input_multiplicities) = len(self.inputs)")
        return []

    def set_multiplicities(self, instance, input_multiplicities, output_multiplicities):
        for input, output in zip(instance.inputs, instance.graph_instance.parent_node_instance.outputs):
            output.set_multiplicity(input.get_multiplicity())

    def deduce_datatypes(self, instance, input_datatypes):
        if len(input_datatypes) != len(self.inputs):
            raise ValueError("GroupOutputNode.deduce_datatypes expects len(input_datatypes) = len(self.inputs)")
        return []

    def set_datatypes(self, instance, input_datatypes, output_datatypes):
        for input, output in zip(instance.inputs, instance.graph_instance.parent_node_instance.outputs):
            output.set_datatype(input.get_effective_datatype())
