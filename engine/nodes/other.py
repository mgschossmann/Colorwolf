from engine import values
from engine.base_node import BaseNode
from .bases import ElementwisePolymorphicNode
from engine.nsvm_backend.program import Program
from common import model


class ShortToBytesNode(model.nodes.ShortToBytesNode, BaseNode):
    def function(self, instance, fn_context):
        integer = max(0, int(instance.get_input(0, fn_context).value))
        high = max(0, min(255, (integer>>8)))
        low = integer%256
        instance.set_output(0, fn_context, values.Integer(high))
        instance.set_output(1, fn_context, values.Integer(low))

    def collect_operations_for_instance(self, prog, instance):
        integer = instance.inputs[0].get_nsvm_bundle(prog).value
        high = prog.secondLeastSignificantByte(integer)
        low = prog.leastSignificantByte(integer)
        instance.outputs[0].set_nsvm_bundle(prog, values.Integer.wbundle(high))
        instance.outputs[1].set_nsvm_bundle(prog, values.Integer.wbundle(low))


class MinNode(model.nodes.MinNode, ElementwisePolymorphicNode):
    nsvm_functions = {
        values.Boolean: Program.boolAnd,
        values.Integer: Program.minInt,
        values.Float: Program.minDouble,
        values.RGBColor: Program.minDouble,
        values.Vector2d: Program.minDouble,
        values.Vector3d: Program.minDouble
    }

    @staticmethod    
    def per_element_function(value1, value2):
        return min(value1, value2)
        

class MaxNode(model.nodes.MaxNode, ElementwisePolymorphicNode):
    nsvm_functions = {
        values.Boolean: Program.boolOr,
        values.Integer: Program.maxInt,
        values.Float: Program.maxDouble,
        values.RGBColor: Program.maxDouble,
        values.Vector2d: Program.maxDouble,
        values.Vector3d: Program.maxDouble
    }

    @staticmethod    
    def per_element_function(value1, value2):
        return max(value1, value2)


class AbsNode(model.nodes.AbsNode, ElementwisePolymorphicNode):
    nsvm_functions = {
        values.Boolean: lambda prog, value: value,
        values.Integer: Program.absInt,
        values.Float: Program.absDouble,
        values.RGBColor: Program.absDouble,
        values.Vector2d: Program.absDouble,
        values.Vector3d: Program.absDouble
    }

    @staticmethod    
    def per_element_function(value):
        if isinstance(value, bool):
            return value
        return abs(value)
