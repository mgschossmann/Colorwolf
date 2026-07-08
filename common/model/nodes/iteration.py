from ..values import DatatypeId
from ..base_node import BaseNode


# warning: this node can instantly crash the program (when length is too big)
class AscendingIntegersNode(BaseNode):
    node_class_id = 41
    node_classname = "Ascending Integers"

    def initialize(self):
        self.add_const_input("start", DatatypeId.INTEGER, 0)
        self.add_const_input("length", DatatypeId.INTEGER, 1)
        self.add_output("integers", DatatypeId.INTEGER)


# warning: this node can instantly crash the program (when length is too big)
class RandomNode(BaseNode):
    """
        outputs a differet sequece of pseudorandom numbers for each second
    """

    node_class_id = 69
    node_classname = "Random"

    def initialize(self):
        self.add_input("time", DatatypeId.FLOAT, 0)
        self.add_const_input("length", DatatypeId.INTEGER, 1)
        self.add_output("numbers", DatatypeId.FLOAT)


# warning: this node can instantly crash the program (when length is too big)
class RandomPermutationNode(BaseNode):
    """
        outputs a differet pseudorandom permutation for each second
    """

    node_class_id = 90
    node_classname = "Random Permutation"

    def initialize(self):
        self.add_input("time", DatatypeId.FLOAT, 0)
        self.add_const_input("length", DatatypeId.INTEGER, 1)
        self.add_input("permuted length", DatatypeId.INTEGER, 1)
        self.add_output("numbers", DatatypeId.INTEGER)


class ConcatenateNode(BaseNode):
    node_class_id = 65
    node_classname = "Concatenate"

    def initialize(self):
        self.add_input("first part", DatatypeId.FLOAT, 0.0)
        self.add_input("second part", DatatypeId.FLOAT, 0.0)
        self.add_output("concatenated", DatatypeId.FLOAT)


class ReverseNode(BaseNode):
    node_class_id = 74
    node_classname = "Reverse"

    def initialize(self):
        self.add_input("array", DatatypeId.FLOAT)
        self.add_output("reversed", DatatypeId.FLOAT)


class ArrayAccessNode(BaseNode):
    node_class_id = 85
    node_classname = "Array Element Access"

    def initialize(self):
        self.add_input("array", DatatypeId.FLOAT, 0)
        self.add_input("index", DatatypeId.INTEGER, 0)
        self.add_input("fallback value", DatatypeId.EMPTY)
        self.add_output("value", DatatypeId.FLOAT)


class ArrayReplaceNode(BaseNode):
    node_class_id = 86
    node_classname = "Array Replace Element"

    def initialize(self):
        self.add_input("array", DatatypeId.FLOAT, 0)
        self.add_input("index", DatatypeId.INTEGER, 0)
        self.add_input("value", DatatypeId.FLOAT, 0)
        self.add_output("array", DatatypeId.FLOAT)
