import math
from engine import values
from engine.base_node import BaseNode
from .bases import FloatOperationNode
from engine.nsvm_backend.program import Program
from common import model


class RadToDegNode(model.nodes.RadToDegNode, FloatOperationNode):
    python_function = staticmethod(lambda v: v*180/math.pi)
    nsvm_function = staticmethod(lambda prog, v: Program.mulDouble(v, Program.load_double_constant(180/math.pi)))


class DegToRadNode(model.nodes.DegToRadNode, FloatOperationNode):
    python_function = staticmethod(lambda v: v*math.pi/180)
    nsvm_function = staticmethod(lambda prog, v: Program.mulDouble(v, Program.load_double_constant(math.pi/180)))


class CartesianToPolarNode(model.nodes.CartesianToPolarNode, BaseNode):
    def function(self, instance, fn_context):
        x = instance.get_input(0, fn_context).value
        y = instance.get_input(1, fn_context).value
        distance = math.sqrt(x*x+y*y)
        angle = math.atan2(y,x)
        instance.set_output(0, fn_context, values.Float(angle))
        instance.set_output(1, fn_context, values.Float(distance))

    def collect_operations_for_instance(self, prog, instance):
        x = instance.inputs[0].get_nsvm_bundle(prog).value
        y = instance.inputs[1].get_nsvm_bundle(prog).value
        distance = prog.sqrt(prog.addDouble(prog.mulDouble(x,x), prog.mulDouble(y,y)))
        angle = prog.atan2(y, x)
        instance.outputs[0].set_nsvm_bundle(prog, values.Float.wbundle(angle))
        instance.outputs[1].set_nsvm_bundle(prog, values.Float.wbundle(distance))


class PolarToCartesianNode(model.nodes.PolarToCartesianNode, BaseNode):
    def function(self, instance, fn_context):
        angle = instance.get_input(0, fn_context).value
        distance = instance.get_input(1, fn_context).value
        x = math.cos(angle)*distance
        y = math.sin(angle)*distance
        instance.set_output(0, fn_context, values.Float(x))
        instance.set_output(1, fn_context, values.Float(y))

    def collect_operations_for_instance(self, prog, instance):
        angle = instance.inputs[0].get_nsvm_bundle(prog).value
        distance = instance.inputs[1].get_nsvm_bundle(prog).value
        x = prog.mulDouble(prog.cos(angle), distance)
        y = prog.mulDouble(prog.sin(angle), distance)
        instance.outputs[0].set_nsvm_bundle(prog, values.Float.wbundle(x))
        instance.outputs[1].set_nsvm_bundle(prog, values.Float.wbundle(y))
