import math
from engine.nsvm_backend.program import Program
from .bases import FloatOperationNode
from common import model


class SineNode(model.nodes.SineNode, FloatOperationNode):
    python_function = staticmethod(math.sin)
    nsvm_function = staticmethod(Program.sin)


class CosineNode(model.nodes.CosineNode, FloatOperationNode):
    python_function = staticmethod(math.cos)
    nsvm_function = staticmethod(Program.cos)


class TangentNode(model.nodes.TangentNode, FloatOperationNode):
    python_function = staticmethod(math.tan)
    nsvm_function = staticmethod(Program.tan)


class ArcsineNode(model.nodes.ArcsineNode, FloatOperationNode):
    python_function = staticmethod(math.asin)
    nsvm_function = staticmethod(Program.asin)


class ArccosineNode(model.nodes.ArccosineNode, FloatOperationNode):
    python_function = staticmethod(math.acos)
    nsvm_function = staticmethod(Program.acos)


class ArctangentNode(model.nodes.ArctangentNode, FloatOperationNode):
    python_function = staticmethod(math.atan)
    nsvm_function = staticmethod(Program.atan)
