from abc import ABC, abstractmethod
from engine import node_function_instances

class NodeFunction(ABC):
    def __init__(self, node):
        self.node = node

        self.sources = []   # can be NodeInputs and other NodeFunctions
        self.sinks = []     # can be NodeOutputs and other NodeFunctions

        self.instances = {}

    @abstractmethod
    def create_instance(self, graph_instance):
        pass

class DefaultNodeFunction(NodeFunction):
    def create_instance(self, graph_instance, node_instance):
        return node_function_instances.DefaultNodeFunctionInstance(graph_instance, self, node_instance)

class GroupInstanceNodeFunction(NodeFunction):
    def create_instance(self, graph_instance, node_instance):
        return node_function_instances.GroupInstanceNodeFunctionInstance(graph_instance, self, node_instance)

class StorageNodeStoreFunction(NodeFunction):
    def create_instance(self, graph_instance, node_instance):
        return node_function_instances.StorageNodeStoreFunctionInstance(graph_instance, self, node_instance)

class StorageNodeLoadFunction(NodeFunction):
    def create_instance(self, graph_instance, node_instance):
        return node_function_instances.StorageNodeLoadFunctionInstance(graph_instance, self, node_instance)
