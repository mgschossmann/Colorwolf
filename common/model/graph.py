from common.exceptions import FileReadingException

from . import values
from .base_node import BaseNode

class Graph():
    all_datatypes = values
    base_node = BaseNode

    def __init__(self):
        self.nodes = []

        self.pipeline = None

        self.num_group_output_nodes = 0

        self.group_dependencies = set()
        self.group_dependencies_valid = False

        self.reset_permanent_node_ids()

    def is_step(self):
        return False

    def is_group(self):
        return False

    def reset_permanent_node_ids(self):
        self.next_permanent_node_id = 0
        for node in self.nodes:
            node.permanent_node_id = self.get_next_permanent_node_id()

    def get_next_permanent_node_id(self):
        result = self.next_permanent_node_id
        self.next_permanent_node_id += 1
        return result

    def set_pipeline(self, pipeline):
        self.pipeline = pipeline

    def disconnect_node_outputs(self, node):
        for remain_node in self.nodes:
            for input in remain_node.inputs:
                if input.connected:
                    if input.source.parent == node:
                        input.set_static()

    def delete_node(self, node):
        if node in self.nodes:
            node.deregister()
            self.disconnect_node_outputs(node)
            self.nodes.remove(node)
            if node.is_group_instance_node():
                self.invalidate_group_dependencies()
            if node.is_group_output_node():
                self.num_group_output_nodes -= 1

    def delete_nodes(self, nodes):
        for node in nodes[:]:
            self.delete_node(node)
        self.update_group_dependencies_if_needed()

    def duplicate_single_node(self, node):
        return node.clone()

    def append_duplicated_node(self, node):
        self.append_node(node)

    def duplicate_nodes(self, nodes):
        new_nodes = []
        for node in nodes[:]:
            new_node = self.duplicate_single_node(node)
            new_nodes.append(new_node)

        for node in new_nodes:
            for input in node.inputs:
                if input.connected:
                    if input.source.parent in nodes:
                        new_node = new_nodes[nodes.index(input.source.parent)]
                        new_output = new_node.outputs[input.source.parent.outputs.index(input.source)]
                        input.source = new_output

        for node in new_nodes:
            self.append_duplicated_node(node)

        self.update_group_dependencies_if_needed()

        return new_nodes

    def append_node(self, node):
        node.set_graph(self)
        node.permanent_node_id = self.get_next_permanent_node_id()
        self.nodes.append(node)
        if node.is_group_instance_node():
            self.invalidate_group_dependencies()
        if node.is_group_output_node():
            self.num_group_output_nodes += 1

    def new_node(self, node_class, x, y):
        node = node_class(x, y)
        self.append_node(node)
        return node

    def merge_from(self, source):
        for node in source.nodes:
            self.append_node(node)

        self.update_group_dependencies_if_needed()

    @classmethod
    def from_description(cls, description, variables_map):
        return cls()

    def append_nodes_from_description(self, description, variables_map, groups_map):
        if "nodes" not in description.keys():
            raise FileReadingException("key 'nodes' not found in graph description")

        if not isinstance(description["nodes"], list):
            raise FileReadingException("key 'nodes' in node description has wrong type")

        nodes_desc = description["nodes"]

        number_of_nodes = len(nodes_desc)
        nodes_list = [None]*number_of_nodes

        for nd in nodes_desc:
            new_node, node_id = self.__class__.base_node.from_description(nd, number_of_nodes, groups_map)

            nodes_list[node_id] = new_node
           
        for n in nodes_list:
            self.append_node(n)
 
        for nd in nodes_desc:
            input_list = nd["inputs"]
            node = nodes_list[nd["node_id"]]
            node.set_inputs_from_description(input_list, nodes_list, variables_map)
            
        return self

    def generate_description(self, node_filter=lambda n:True, node_id_mapping=None):
        if node_id_mapping is None:
            node_id_mapping = self.nodes.index
        node_descriptors = []
        for node in self.nodes:
            if node_filter(node):
                node_desc = node.generate_description(self.nodes, node_filter, node_id_mapping)
                node_descriptors.append(node_desc)

        graph_desc = {
            "nodes" : node_descriptors
        }
        
        return graph_desc

    def clone(self):
        if self.pipeline is None:
            raise RuntimeError("Graphs can only be cloned if they are part of a pipeline")
        self.pipeline.generate_variable_ids()
        variables_map = {v.variable_id: v for v in self.pipeline.variables}
        if len(variables_map) != len(self.pipeline.variables):
            raise RuntimeError("Generating unique variables failed. This is a BUG!")
        description = self.generate_description()
        new_graph = self.__class__.from_description(description, variables_map)
        new_graph.append_nodes_from_description(description, variables_map, self.pipeline.groups)
        self.update_group_dependencies_if_needed()
        return new_graph

    def calculate_group_dependencies(self, dependencies):
        if self not in dependencies:
            dependencies.add(self)
            for node in self.nodes:
                node.calculate_group_dependencies(dependencies)

    def update_group_dependencies_if_needed(self, update_ui=True):
        if self.group_dependencies_valid:
            return False
        new_dependencies = set()
        self.calculate_group_dependencies(new_dependencies)
        self.group_dependencies = new_dependencies
        return True

    def invalidate_group_dependencies(self):
        self.group_dependencies_valid = False

    def depends_on_graph(self, other):
        self.update_group_dependencies_if_needed()
        return other in self.group_dependencies

    def deregister(self):
        for node in self.nodes:
            node.deregister()