from ..values import DatatypeId
from ..base_node import BaseNode


class InputNode(BaseNode):
    node_class_id = 17
    node_classname = "Read Variable"

    def initialize(self):
        self.add_const_input("variable", DatatypeId.VARIABLE_REFERENCE, None)
        self.add_output("value", DatatypeId.FLOAT)


class OutputNode(BaseNode):
    node_class_id = 19
    node_classname = "Write Variable"

    def initialize(self):
        self.add_const_input("variable", DatatypeId.VARIABLE_REFERENCE, None)
        self.add_input("value", DatatypeId.FLOAT, 0)


class IndexedInputNode(BaseNode):
    node_class_id = 42
    node_classname = "Read Variable Element"

    def initialize(self):
        self.add_const_input("variable", DatatypeId.VARIABLE_REFERENCE, None)
        self.add_input("index", DatatypeId.INTEGER, 0)
        self.add_input("fallback value", DatatypeId.EMPTY)
        self.add_output("value", DatatypeId.FLOAT)


class IndexedOutputNode(BaseNode):
    node_class_id = 43
    node_classname = "Write Variable Element"

    def initialize(self):
        self.add_const_input("variable", DatatypeId.VARIABLE_REFERENCE, None)
        self.add_input("index", DatatypeId.INTEGER, 0)
        self.add_input("value", DatatypeId.FLOAT, 0)


class VariableLengthNode(BaseNode):
    node_class_id = 44
    node_classname = "Variable Length"

    def initialize(self):
        self.add_const_input("variable", DatatypeId.VARIABLE_REFERENCE, None)
        self.add_output("length", DatatypeId.INTEGER)
