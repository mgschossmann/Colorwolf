import selectors
import inspect
from collections.abc import Callable
import functools

from common import mutable
from engine.base_node import BaseNode
from common.pollable_queue import PollableQueue
from engine.replayed_object import required_value_deserializers, required_reference_deserializers
from engine.pipeline import Pipeline
from engine.variable import Variable
from engine.node_elements import NodeOutput
from engine.graph_instance import GraphInstance
from engine.graph import Graph
from engine import nodes
from common.model.step import ActivationOperator
from common.model.values import DatatypeId
from engine import values

from common import model


value_deserializers = {}
reference_deserializers = {}

@staticmethod
def value_deserializer(method):
    signature = inspect.signature(method)
    assert len(signature.parameters) == 2
    value_deserializers[signature.return_annotation] = method
    return method

@staticmethod
def reference_deserializer(method):
    signature = inspect.signature(method)
    assert len(signature.parameters) == 2
    reference_deserializers[signature.return_annotation] = method
    return method

@value_deserializer
def deserialize_bool(model, value) -> bool:
    return value

@value_deserializer
def deserialize_int(model, value) -> int:
    return value

@value_deserializer
def deserialize_optional_int(model, value) -> int | None:
    return value

@value_deserializer
def deserialize_float(model, value) -> float:
    return value

@value_deserializer
def deserialize_str(model, value) -> str:
    return value

@value_deserializer
def deserialize_position(model, value) -> mutable.Position:
    return mutable.Position(value[0], value[1])

@value_deserializer
def deserialize_node_constructor(model, value) -> Callable[[float, float], BaseNode] | functools.partial:
    function = nodes.all_node_classes_by_id[value[0]]
    if len(value) == 2:
        function = functools.partial(function, model.resolve_tree_path(value[1]))
    return function

@value_deserializer
def deserialize_datatype_id(model, value) -> model.values.DatatypeId:
    return value

@value_deserializer
def deserialize_graph(model, value) -> model.Graph:
    model.pipeline.generate_variable_ids()
    variables_map = {v.variable_id: v for v in model.pipeline.variables}
    graph = Graph.from_description(value, variables_map)
    graph.append_nodes_from_description(value, variables_map, model.pipeline.groups)
    return graph

@value_deserializer
def deserialize_value(model, value) -> model.values.BaseValue:
    model.pipeline.generate_variable_ids()
    variables_map = {v.variable_id: v for v in model.pipeline.variables}
    type_id, description = value
    type_id = DatatypeId(type_id)
    return values.all_datatypes_by_id[type_id].from_description(description, variables_map)

@value_deserializer
def deserialize_pipeline(model, value) -> model.Pipeline:
    return Pipeline.from_description(value)

@value_deserializer
def deserialize_float_or_int(model, value) -> float | int:
    return value

@value_deserializer
def deserialize_activation_operator(model, value) -> ActivationOperator:
    return value

@value_deserializer
def deserialize_string_list(model, value) -> list[str]:
    return value

@value_deserializer
def deserialize_dict(model, value) -> dict:
    return value

@reference_deserializer
def deserialize_reference_to_variable(model, value) -> Variable:
    return model.resolve_tree_path(value)

@reference_deserializer
def deserialize_reference_to_optional_variable(model, value) -> Variable | None:
    return None if value is None else model.resolve_tree_path(value)

@reference_deserializer
def deserialize_reference_to_node_output(model, value) -> NodeOutput:
    return model.resolve_tree_path(value)

@reference_deserializer
def deserialize_list_of_node_references(model, value) ->  list[BaseNode]:
    return [model.resolve_tree_path(tree_path) for tree_path in value]

@reference_deserializer
def deserialize_reference_to_graph_instance(model, value) -> GraphInstance | None:
    root_location, *node_locations = value
    root = model.resolve_tree_path(root_location)
    if not root.is_step():
        return None
    
    result = root.graph_instance
    for node_location in node_locations:
        instancing_node = model.resolve_tree_path(node_location)
        assert isinstance(instancing_node, nodes.GroupInstanceNode)
        if result not in instancing_node.instances:
            return None
        node_instance = instancing_node.instances[result]
        result = node_instance.group_instance
    return result


class ModelPlayer:
    def __init__(self, main_loop, model):
        assert set(value_deserializers.keys()).issuperset(required_value_deserializers), f"Missing value deserializers for {required_value_deserializers - set(value_deserializers.keys())}"
        assert set(reference_deserializers.keys()).issuperset(required_reference_deserializers), f"Missing reference deserializers for {required_reference_deserializers - set(reference_deserializers.keys())}"
        self.main_loop = main_loop
        self.model = model
        self.queue = PollableQueue()
        self.main_loop.sel.register(self.queue.fd, selectors.EVENT_READ, self.on_queue_fd)

    def dispatch(self, name, tree_path, *arguments):
        object = self.model.resolve_tree_path(tree_path)
        method, parameter_types = object.resolve_replayed_method(name)
        assert len(parameter_types) == len(arguments)

        deserialized_args = (
            reference_deserializers[arg_type](self.model, arg) if is_reference else value_deserializers[arg_type](self.model, arg)
            for arg, (arg_type, is_reference) in zip(arguments, parameter_types)
        )

        method(*deserialized_args)

    def on_queue_fd(self, fd, mask):
        for recorded_method_call in self.queue.get_all():
            #print(recorded_method_call)
            self.dispatch(*recorded_method_call)

    def close(self):
        self.queue.close()

    def __enter__(self):
        return self

    def __exit__(self, type, value, traceback):
        self.close()