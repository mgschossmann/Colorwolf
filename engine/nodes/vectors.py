from engine import values
from engine.base_node import BaseNode
from common import model


class CombineVector2dNode(model.nodes.CombineVector2dNode, BaseNode):
    def function(self, instance, fn_context):
        x = instance.get_input(0, fn_context).value
        y = instance.get_input(1, fn_context).value
        instance.set_output(0, fn_context, values.Vector2d(x, y))

    def collect_operations_for_instance(self, prog, instance):
        x = instance.inputs[0].get_nsvm_bundle(prog).value
        y = instance.inputs[1].get_nsvm_bundle(prog).value
        instance.outputs[0].set_nsvm_bundle(prog, values.Vector2d.wbundle(x, y))


class CombineVector3dNode(model.nodes.CombineVector3dNode, BaseNode):
    def function(self, instance, fn_context):
        x = instance.get_input(0, fn_context).value
        y = instance.get_input(1, fn_context).value
        z = instance.get_input(2, fn_context).value
        instance.set_output(0, fn_context, values.Vector3d(x, y, z))

    def collect_operations_for_instance(self, prog, instance):
        x = instance.inputs[0].get_nsvm_bundle(prog).value
        y = instance.inputs[1].get_nsvm_bundle(prog).value
        z = instance.inputs[2].get_nsvm_bundle(prog).value
        instance.outputs[0].set_nsvm_bundle(prog, values.Vector3d.wbundle(x, y, z))


class SplitVector2dNode(model.nodes.SplitVector2dNode, BaseNode):
    def function(self, instance, fn_context):
        x = instance.get_input(0, fn_context).x
        y = instance.get_input(0, fn_context).y
        instance.set_output(0, fn_context, values.Float(x))
        instance.set_output(1, fn_context, values.Float(y))

    def collect_operations_for_instance(self, prog, instance):
        vector = instance.inputs[0].get_nsvm_bundle(prog)
        instance.outputs[0].set_nsvm_bundle(prog, values.Float.wbundle(vector.x))
        instance.outputs[1].set_nsvm_bundle(prog, values.Float.wbundle(vector.y))


class SplitVector3dNode(model.nodes.SplitVector3dNode, BaseNode):
    def function(self, instance, fn_context):
        x = instance.get_input(0, fn_context).x
        y = instance.get_input(0, fn_context).y
        z = instance.get_input(0, fn_context).z
        instance.set_output(0, fn_context, values.Float(x))
        instance.set_output(1, fn_context, values.Float(y))
        instance.set_output(2, fn_context, values.Float(z))

    def collect_operations_for_instance(self, prog, instance):
        vector = instance.inputs[0].get_nsvm_bundle(prog)
        instance.outputs[0].set_nsvm_bundle(prog, values.Float.wbundle(vector.x))
        instance.outputs[1].set_nsvm_bundle(prog, values.Float.wbundle(vector.y))
        instance.outputs[2].set_nsvm_bundle(prog, values.Float.wbundle(vector.z))
