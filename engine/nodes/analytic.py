import math
from .bases import FloatOperationNode
from engine.nsvm_backend.program import Program
from common import model


class PowerNode(model.nodes.PowerNode, FloatOperationNode):
    nsvm_function = staticmethod(Program.pow)

    @staticmethod
    def python_function(base, exponent):
        if base < 0:
            return math.nan
        else:
            try:
                return base**exponent
            except OverflowError:
                return math.inf


class ExpNode(model.nodes.ExpNode, FloatOperationNode):
    nsvm_function = staticmethod(Program.exp)

    @staticmethod
    def python_function(exponent):
        try:
            return math.exp(exponent)
        except OverflowError:
            return math.inf


class LogarithmNode(model.nodes.LogarithmNode, FloatOperationNode):
    @staticmethod
    def python_function(base, power):
        if base <= 0 or power <= 0 or base == 1:
            return math.nan
        else:
            return math.log2(power) / math.log2(base)

    @staticmethod
    def nsvm_function(prog, base, power):
        return prog.divDouble(prog.log2(power), prog.log2(base))


class NaturalLogarithmNode(model.nodes.NaturalLogarithmNode, FloatOperationNode):
    nsvm_function = staticmethod(Program.log)

    @staticmethod
    def python_function(power):
        if power <= 0.0:
            return math.nan
        else:
            return math.log(power)


class Log1pNode(model.nodes.Log1pNode, FloatOperationNode):
    nsvm_function = staticmethod(Program.log1p)

    @staticmethod
    def python_function(x):
        if x <= -1.0:
            return math.nan
        else:
            return math.log1p(x)
