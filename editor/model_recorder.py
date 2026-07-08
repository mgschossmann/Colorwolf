from collections.abc import Callable
import inspect
import functools

from common import mutable
from editor.base_node import BaseNode
from editor.recorded_object import required_value_serializers, required_reference_serializers
from editor.variable import Variable
from editor.node_elements import NodeOutput
from editor.graph_instance import GraphInstance
from common.model.step import ActivationOperator

from common import model


value_serializers = {}
reference_serializers = {}

@staticmethod
def value_serializer(method):
    parameters = list(inspect.signature(method).parameters.values())
    assert len(parameters) == 1
    value_serializers[parameters[0].annotation] = method
    return method

@staticmethod
def reference_serializer(method):
    parameters = list(inspect.signature(method).parameters.values())
    assert len(parameters) == 1
    reference_serializers[parameters[0].annotation] = method
    return method

@value_serializer
def serialize_bool(value: bool):
    return value

@value_serializer
def serialize_int(value: int):
    return value

@value_serializer
def serialize_optional_int(value: int | None):
    return value

@value_serializer
def serialize_float(value: float):
    return value

@value_serializer
def serialize_str(value: str):
    return value

@value_serializer
def serialize_position(value: mutable.Position):
    return (value.x, value.y)

@value_serializer
def serialize_node_constructor(value: Callable[[float, float], BaseNode] | functools.partial):
    if isinstance(value, functools.partial):
        return (value.func.node_class_id, value.args[0].serialize_tree_position())
    return (value.node_class_id, )

@value_serializer
def serialize_datatype_id(value: model.values.DatatypeId):
    return value

@value_serializer
def serialize_graph(value: model.Graph):
    return value.generate_description()

@value_serializer
def serialize_value(value: model.values.BaseValue):
    return (value.type_id, value.generate_description())

@value_serializer
def serialize_pipeline(value: model.Pipeline):
    return value.generate_description()

@value_serializer
def serialize_float_or_int(value: float | int):
    return value

@value_serializer
def serialize_activation_operator(value: ActivationOperator):
    return value

@value_serializer
def serialize_string_list(value: list[str]):
    return value

@value_serializer
def serialize_dict(value: dict):
    return value

@reference_serializer
def serialize_reference_to_variable(value: Variable):
    return value.serialize_tree_position()

@reference_serializer
def serialize_reference_to_optional_variable(value: Variable | None):
    return None if value is None else value.serialize_tree_position()

@reference_serializer
def serialize_reference_to_node_output(value: NodeOutput):
    return value.serialize_tree_position()

@reference_serializer
def serialize_list_of_node_references(value: list[BaseNode]):
    return [node.serialize_tree_position() for node in value]

@reference_serializer
def serialize_reference_to_graph_instance(value: GraphInstance):
    assert value.root is not None # we do not synchronize changes to dummies
    root_location = value.root.serialize_tree_position()
    node_locations = [n.serialize_tree_position() for n in value.instancing_nodes]
    return (root_location, *node_locations)


class ModelRecorder:
    def __init__(self):
        assert set(value_serializers.keys()).issuperset(required_value_serializers), f"Missing value serializers for {required_value_serializers - set(value_serializers.keys())}"
        assert set(reference_serializers.keys()).issuperset(required_reference_serializers), f"Missing reference serializers for {required_reference_serializers - set(reference_serializers.keys())}"
        self.call_depth = 0

    def notify_about_method_call(self, name, position, args):
        print((name, position, args))

    def enter_method_call(self, recorded_method, obj, args, kwargs):
        if self.call_depth == 0 and not recorded_method.record_after_call:
            self.serialize_call_and_notify(recorded_method, obj, args, kwargs)
        self.call_depth += 1

    def serialize_call_and_notify(self, recorded_method, obj, args, kwargs):
        bound_args = recorded_method.signature.bind(obj, *args, **kwargs)
        bound_args.apply_defaults()
        serialized_args = [
            reference_serializers[arg_type](arg) if is_reference else value_serializers[arg_type](arg)
            for arg, (arg_type, is_reference) in zip(bound_args.args[1:], recorded_method.parameter_types)
        ]
        self.notify_about_method_call(recorded_method.name, obj.serialize_tree_position(), serialized_args)

    def exit_method_call(self, recorded_method, obj, args, kwargs, retval):
        self.call_depth -= 1
        if self.call_depth == 0:
            if recorded_method.only_if_true and retval is True:
                self.serialize_call_and_notify(recorded_method, obj, args, kwargs)

    def exception_raised(self):
        self.call_depth -= 1