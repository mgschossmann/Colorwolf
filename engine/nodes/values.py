from engine.base_node import BaseNode
from common import model


class BooleanValueNode(model.nodes.BooleanValueNode, BaseNode):
    def function(self, instance, fn_context):
        instance.set_output(0, fn_context, instance.get_input(0, fn_context).clone())

    def collect_operations_for_instance(self, prog, instance):
        instance.outputs[0].set_nsvm_bundle(prog, instance.inputs[0].get_nsvm_bundle(prog))


class IntegerValueNode(model.nodes.IntegerValueNode, BaseNode):
    def function(self, instance, fn_context):
        instance.set_output(0, fn_context, instance.get_input(0, fn_context).clone())

    def collect_operations_for_instance(self, prog, instance):
        instance.outputs[0].set_nsvm_bundle(prog, instance.inputs[0].get_nsvm_bundle(prog))


class FloatValueNode(model.nodes.FloatValueNode, BaseNode):
    def function(self, instance, fn_context):
        instance.set_output(0, fn_context, instance.get_input(0, fn_context).clone())

    def collect_operations_for_instance(self, prog, instance):
        instance.outputs[0].set_nsvm_bundle(prog, instance.inputs[0].get_nsvm_bundle(prog))


class ColorValueNode(model.nodes.ColorValueNode, BaseNode):
    def function(self, instance, fn_context):
        instance.set_output(0, fn_context, instance.get_input(0, fn_context).clone())

    def collect_operations_for_instance(self, prog, instance):
        instance.outputs[0].set_nsvm_bundle(prog, instance.inputs[0].get_nsvm_bundle(prog))


class VariableReferenceValueNode(model.nodes.VariableReferenceValueNode, BaseNode):
    def function(self, instance, fn_context):
        instance.set_output(0, fn_context, instance.get_input(0, fn_context).clone())

    def collect_operations_for_instance(self, prog, instance):
        pass    # always const (as there are no live variable references)


class Vector2dValueNode(model.nodes.Vector2dValueNode, BaseNode):
    def function(self, instance, fn_context):
        instance.set_output(0, fn_context, instance.get_input(0, fn_context).clone())

    def collect_operations_for_instance(self, prog, instance):
        instance.outputs[0].set_nsvm_bundle(prog, instance.inputs[0].get_nsvm_bundle(prog))


class Vector3dValueNode(model.nodes.Vector3dValueNode, BaseNode):
    def function(self, instance, fn_context):
        instance.set_output(0, fn_context, instance.get_input(0, fn_context).clone())

    def collect_operations_for_instance(self, prog, instance):
        instance.outputs[0].set_nsvm_bundle(prog, instance.inputs[0].get_nsvm_bundle(prog))


class EventValueNode(model.nodes.EventValueNode, BaseNode):
    def function(self, instance, fn_context):
        instance.set_output(0, fn_context, instance.get_input(0, fn_context).clone())

    def deduce_constnesses(self, instance, input_constnesses):
        return [False]

    def collect_operations_for_instance(self, prog, instance):
        instance.outputs[0].set_nsvm_bundle(prog, instance.inputs[0].get_nsvm_bundle(prog))
