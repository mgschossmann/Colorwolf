from ..values import DatatypeId
from ..base_node import BaseNode


class NegateNode(BaseNode):
    node_class_id = 24
    node_classname = "Negate"

    def initialize(self):
        self.add_input("value", DatatypeId.BOOLEAN, False)
        self.add_output("negated", DatatypeId.BOOLEAN)
    

class CompareGreaterThanNode(BaseNode):
    node_class_id = 25
    node_classname = "Greater Than"

    def initialize(self):
        self.add_input("v1", DatatypeId.FLOAT, 0)
        self.add_input("v2", DatatypeId.FLOAT, 0)
        self.add_output("v1 > v2", DatatypeId.BOOLEAN)


class CompareLessThanNode(BaseNode):
    node_class_id = 26
    node_classname = "Less Than"

    def initialize(self):
        self.add_input("v1", DatatypeId.FLOAT, 0)
        self.add_input("v2", DatatypeId.FLOAT, 0)
        self.add_output("v1 < v2", DatatypeId.BOOLEAN)


class CompareGreaterEqualNode(BaseNode):
    node_class_id = 88
    node_classname = "Greater or Equal"

    def initialize(self):
        self.add_input("v1", DatatypeId.FLOAT, 0)
        self.add_input("v2", DatatypeId.FLOAT, 0)
        self.add_output("v1 >= v2", DatatypeId.BOOLEAN)


class CompareLessEqualNode(BaseNode):
    node_class_id = 89
    node_classname = "Less or Equal"

    def initialize(self):
        self.add_input("v1", DatatypeId.FLOAT, 0)
        self.add_input("v2", DatatypeId.FLOAT, 0)
        self.add_output("v1 <= v2", DatatypeId.BOOLEAN)


class CompareEqualNode(BaseNode):
    node_class_id = 27
    node_classname = "Equal"

    def initialize(self):
        self.add_input("v1", DatatypeId.FLOAT, 0)
        self.add_input("v2", DatatypeId.FLOAT, 0)
        self.add_output("v1 = v2", DatatypeId.BOOLEAN)


class ChoiceNode(BaseNode):   # if then else
    node_class_id = 33
    node_classname = "Choice"

    def initialize(self):
        self.add_input("condition", DatatypeId.BOOLEAN, False)
        self.add_input("if False", DatatypeId.FLOAT, 0)
        self.add_input("if True", DatatypeId.FLOAT, 0)
        self.add_output("chosen", DatatypeId.FLOAT)
