from ..values import DatatypeId
from ..base_node import BaseNode


class AddNode(BaseNode):
    node_class_id = 1
    node_classname = "Add"

    def initialize(self):
        self.add_input("value 1", DatatypeId.FLOAT, 0)
        self.add_input("value 2", DatatypeId.FLOAT, 0)
        self.add_output("sum", DatatypeId.FLOAT)


class SubtractNode(BaseNode):
    node_class_id = 2
    node_classname = "Subtract"

    def initialize(self):
        self.add_input("value 1", DatatypeId.FLOAT, 0)
        self.add_input("value 2", DatatypeId.FLOAT, 0)
        self.add_output("difference", DatatypeId.FLOAT)


class MultiplyNode(BaseNode):
    node_class_id = 3
    node_classname = "Multiply"

    def initialize(self):
        self.add_input("value 1", DatatypeId.FLOAT, 1)
        self.add_input("value 2", DatatypeId.FLOAT, 1)
        self.add_output("product", DatatypeId.FLOAT)


class DivideNode(BaseNode):
    node_class_id = 4
    node_classname = "Divide"

    def initialize(self):
        self.add_input("value", DatatypeId.FLOAT, 1)
        self.add_input("divisor", DatatypeId.FLOAT, 1)
        self.add_output("quotient", DatatypeId.FLOAT)


class ModuloNode(BaseNode):
    node_class_id = 16
    node_classname = "Modulo"

    def initialize(self):
        self.add_input("value", DatatypeId.FLOAT, 1)
        self.add_input("divisor", DatatypeId.FLOAT, 1)
        self.add_output("modulo", DatatypeId.FLOAT)
