import math
from engine.nsvm_backend.program import Program
from .bases import RoundingNode
from common import model


def checked_round(rounding_function):
    def function(value):
        if math.isnan(value):
            return 0
        if math.isinf(value):
            if value > 0:
                return (1 << 63) - 1
            else:
                return - (1 << 63)
        return rounding_function(value)
    return function


class RoundNode(model.nodes.RoundNode, RoundingNode):
    node_class_id = 30
    node_classname = "Round"
    python_function = staticmethod(checked_round(round))
    nsvm_function = staticmethod(Program.roundeven)


class FloorNode(model.nodes.FloorNode, RoundingNode):
    node_class_id = 31
    node_classname = "Floor"
    python_function = staticmethod(checked_round(math.floor))
    nsvm_function = staticmethod(Program.floor)


class CeilNode(model.nodes.CeilNode, RoundingNode):
    node_class_id = 32
    node_classname = "Ceil"
    python_function = staticmethod(checked_round(math.ceil))
    nsvm_function = staticmethod(Program.ceil)
