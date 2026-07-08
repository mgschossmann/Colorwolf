import itertools
from collections.abc import Callable
import functools

from engine.node_functions import NodeFunction
from engine.node_elements import NodeInput

from engine.node_instance import NodeInstance

from common.topological_ordering import TopologicalOrderingNode, TopologicalOrdering

from common import util

from common import model

from engine import values
from engine.base_node import BaseNode

from engine.replayed_object import ReplayedObject, replayedmethod


class Graph(model.Graph, ReplayedObject):
    all_datatypes = values
    base_node = BaseNode
    
    def __init__(self):
        super().__init__()
        self.instances = []
        self.topological_sorting_valid = False
        self.previous_sorting_success = True
        self.ordered_nodes = []
        self.ordered_functions = []

    def resolve_tree_path(self, tree_path):
        if len(tree_path) >= 2 and tree_path[0] == "node":
            index = int(tree_path[1])
            return self.nodes[index].resolve_tree_path(tree_path[2:])
        return super().resolve_tree_path(tree_path)

    def delete_node(self, node):
        super().delete_node(node)
        self.invalidate_topological_sorting()

    @replayedmethod(reference_parameters={"nodes"})
    def delete_nodes(self, nodes: list[BaseNode]):
        return super().delete_nodes(nodes)

    def duplicate_single_node(self, node):
        new_node = super().duplicate_single_node(node)
        for node_instance in node.instances.values():
            node_instance.clone(new_node)
        return new_node

    def append_duplicated_node(self, node):
        self.append_node(node, create_instances=False)

    @replayedmethod(reference_parameters={"nodes"})
    def duplicate_nodes(self, nodes: list[BaseNode]):
        new_nodes = super().duplicate_nodes(nodes)
        return new_nodes

    def append_node(self, node, create_instances=True):
        super().append_node(node)
        if create_instances:
            for instance in self.instances:
                NodeInstance(instance, node)
        self.invalidate_topological_sorting()

    @replayedmethod
    def new_node(self, node_class: Callable[[float, float], BaseNode] | functools.partial, x: float, y: float):
        return super().new_node(node_class, x, y)

    @replayedmethod
    def merge_from(self, source: model.Graph):
        return super().merge_from(source)

    def on_topological_sorting_invalidated(self):
        for instance in self.instances:
            instance.on_topological_sorting_invalidated()

    def on_static_inputs_invalidated(self, start_node=None):
        pass

    def on_function_invalidated(self, start_node=None):
        pass

    def invalidate_topological_sorting(self):
        self.topological_sorting_valid = False

        for instance in self.instances:
            instance.invalidate_function()

        self.on_topological_sorting_invalidated()

    def invalidate_static_inputs(self, start_node=None):

        for instance in self.instances:
            instance.invalidate_function()

        self.on_static_inputs_invalidated(start_node)

    def invalidate_function(self, start_node=None):

        for instance in self.instances:
            instance.invalidate_function()

        self.on_function_invalidated(start_node)


    def sort_functions_if_needed(self):
        if self.topological_sorting_valid:
            return self.previous_sorting_success
        else:
            return self.sort_functions()

    def sort_functions(self):
        success = True

        self.topological_sorting_valid = True

        for graph_instance in self.instances:
            graph_instance.sorted_node_instances = []
            graph_instance.sorted_function_instances = []

        functions = list(itertools.chain(*[node.functions for node in self.nodes]))
        inputs = list(itertools.chain(*[node.inputs for node in self.nodes]))

        for input in inputs:
            input.recursive = False

        def compute_ordering():
            ordering = TopologicalOrdering()
            function_nodes = {
                function : TopologicalOrderingNode(ordering, function)
                for function in functions
            }

            input_nodes = {
                input : TopologicalOrderingNode(ordering, input)
                for input in inputs
            }

            # build dependency graph
            for function in functions:
                for source in function.sources:
                    if isinstance(source, NodeFunction):
                        function_nodes[function].add_source(function_nodes[source])
                    if isinstance(source, NodeInput):
                        function_nodes[function].add_source(input_nodes[source])

            for input in inputs:
                if input.connected and not input.recursive:
                    dependency = input.source.function_source
                    assert dependency is not None
                    input_nodes[input].add_source(function_nodes[dependency])

            ordering.compute()
            return ordering

        ordering = compute_ordering()

        if ordering.has_cycles():
            cycles = ordering.get_cycles()
            affected_functions_and_inputs = set(x for c in cycles for (x, _) in c)
            affected_functions = [x for x in affected_functions_and_inputs if isinstance(x, NodeFunction)]
            print(util.print_bold_red(f"Found {len(cycles)} cycles spanning a total of {len(affected_functions)} functions"))
            recursive_inputs = [x for x in affected_functions_and_inputs if isinstance(x, NodeInput)]
            for input in recursive_inputs:
                input.recursive = True
            ordering = compute_ordering()
            assert not ordering.has_cycles()
            success = False
        self.ordered_functions = [x for x in ordering.get_order() if isinstance(x, NodeFunction)]

        for function in self.ordered_functions:
            for graph_instance, function_instance in function.instances.items():
                graph_instance.sorted_function_instances.append(function_instance)

        ordered_nodes = []

        for function in reversed(self.ordered_functions):
            if function.node not in ordered_nodes:
                ordered_nodes.append(function.node)

        self.ordered_nodes = ordered_nodes[::-1]

        for node in self.ordered_nodes:
            for graph_instance, node_instance in node.instances.items():
                graph_instance.sorted_node_instances.append(node_instance)

        for node in self.ordered_nodes:
            if node.is_group_instance_node():
                node.group.sort_functions_if_needed()

        self.previous_sorting_success = success
        return success

    def collect_compilation_feedback(self):
        node_compilation_feedback = [cf for cf in (node.collect_compilation_feedback() for node in self.nodes) if cf is not None]
        if len(node_compilation_feedback) == 0:
            return None
        return (node_compilation_feedback, )