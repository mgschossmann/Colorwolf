import math
from ..values import DatatypeId
from ..base_node import BaseNode


class PowerNode(BaseNode):
    node_class_id = 53
    node_classname = "Power"

    def initialize(self):
        self.add_input("base", DatatypeId.FLOAT, math.e)
        self.add_input("exponent", DatatypeId.FLOAT, 1.0)
        self.add_output("power", DatatypeId.FLOAT)


class ExpNode(BaseNode):
    node_class_id = 54
    node_classname = "Exp"

    def initialize(self):
        self.add_input("exponent", DatatypeId.FLOAT, 0)
        self.add_output("power", DatatypeId.FLOAT)


class LogarithmNode(BaseNode):
    node_class_id = 55
    node_classname = "Logarithm"

    def initialize(self):
        self.add_input("base", DatatypeId.FLOAT, math.e)
        self.add_input("power", DatatypeId.FLOAT, 1.0)
        self.add_output("exponent", DatatypeId.FLOAT)


class NaturalLogarithmNode(BaseNode):
    node_class_id = 56
    node_classname = "Natural Logarithm"

    def initialize(self):
        self.add_input("power", DatatypeId.FLOAT, 1.0)
        self.add_output("exponent", DatatypeId.FLOAT)


class Log1pNode(BaseNode):
    node_class_id = 57
    node_classname = "log1p"

    def initialize(self):
        self.add_input("x", DatatypeId.FLOAT, 1.0)
        self.add_output("ln(x+1)", DatatypeId.FLOAT)
