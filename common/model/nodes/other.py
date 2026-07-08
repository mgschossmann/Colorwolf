from ..values import DatatypeId
from ..base_node import BaseNode


class ShortToBytesNode(BaseNode):
    node_class_id = 15
    node_classname = "Short to Bytes"

    def initialize(self):
        self.add_input("integer", DatatypeId.INTEGER, 0)
        self.add_output("high", DatatypeId.INTEGER)
        self.add_output("low", DatatypeId.INTEGER)


class MinNode(BaseNode):
    node_class_id = 28
    node_classname = "Min"

    def initialize(self):
        self.add_input("value 1", DatatypeId.FLOAT, 0)
        self.add_input("value 2", DatatypeId.FLOAT, 0)
        self.add_output("min", DatatypeId.FLOAT)
        

class MaxNode(BaseNode):
    node_class_id = 29
    node_classname = "Max"

    def initialize(self):
        self.add_input("value 1", DatatypeId.FLOAT, 0)
        self.add_input("value 2", DatatypeId.FLOAT, 0)
        self.add_output("max", DatatypeId.FLOAT)


class AbsNode(BaseNode):
    node_class_id = 70
    node_classname = "Absolute"

    def initialize(self):
        self.add_input("value", DatatypeId.FLOAT, 0)
        self.add_output("absolute", DatatypeId.FLOAT)
