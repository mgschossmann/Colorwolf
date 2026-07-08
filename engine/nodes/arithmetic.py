import math
from engine import values
from engine.nsvm_backend.program import Program
from .bases import ElementwisePolymorphicNode
from .bases import FloatOperationNode
from common import model


class AddNode(model.nodes.AddNode, ElementwisePolymorphicNode):
    supported_datatypes = [
        # Boolean is not supported, as arithmetic results are not in Boolean range
        values.Integer,
        values.Float,
        values.RGBColor,
        values.Vector2d,
        values.Vector3d
    ]

    nsvm_functions = {
        values.Integer: Program.addInt,
        values.Float: Program.addDouble,
        values.RGBColor: Program.addDouble,
        values.Vector2d: Program.addDouble,
        values.Vector3d: Program.addDouble
    }

    @staticmethod    
    def per_element_function(value1, value2):
        return value1 + value2


class SubtractNode(model.nodes.SubtractNode, ElementwisePolymorphicNode):
    supported_datatypes = [
        # Boolean is not supported, as arithmetic results are not in Boolean range
        values.Integer,
        values.Float,
        values.RGBColor,
        values.Vector2d,
        values.Vector3d
    ]

    nsvm_functions = {
        values.Integer: Program.subInt,
        values.Float: Program.subDouble,
        values.RGBColor: Program.subDouble,
        values.Vector2d: Program.subDouble,
        values.Vector3d: Program.subDouble
    }

    @staticmethod    
    def per_element_function(value1, value2):
        return value1 - value2


class MultiplyNode(model.nodes.MultiplyNode, ElementwisePolymorphicNode):
    nsvm_functions = {
        values.Boolean: Program.boolAnd,
        values.Integer: Program.mulInt,
        values.Float: Program.mulDouble,
        values.RGBColor: Program.mulDouble,
        values.Vector2d: Program.mulDouble,
        values.Vector3d: Program.mulDouble
    }

    @staticmethod    
    def per_element_function(value1, value2):
        return value1 * value2


class DivideNode(model.nodes.DivideNode, FloatOperationNode):
    nsvm_function = staticmethod(Program.divDouble)

    supported_datatypes = [
        values.Float,
        values.RGBColor,
        values.Vector2d,
        values.Vector3d
    ]

    @staticmethod
    def python_function(value, divisor):
        if divisor == 0: # also handles 0.0 and False
            out_quotient = math.nan
        else:
            out_quotient = value / divisor
        return out_quotient


class ModuloNode(model.nodes.ModuloNode, ElementwisePolymorphicNode):
    supported_datatypes = [
        values.Integer,
        values.Float,
        values.RGBColor,
        values.Vector2d,
        values.Vector3d
    ]

    nsvm_functions = {
        values.Integer: Program.modInt,
        values.Float: Program.modDouble,
        values.RGBColor: Program.modDouble,
        values.Vector2d: Program.modDouble,
        values.Vector3d: Program.modDouble
    }

    def per_element_function(self, value, divisor):
        if divisor == 0 or divisor == 0.0:
            out_modulo = 0.0
        else:
            out_modulo = value % divisor
        return out_modulo
