from ..values import DatatypeId
from ..base_node import BaseNode


class PiConstantNode(BaseNode):
    node_class_id = 51
    node_classname = "Pi"

    def initialize(self):
        self.add_output("pi", DatatypeId.FLOAT)


class EConstantNode(BaseNode):
    node_class_id = 52
    node_classname = "E"

    def initialize(self):
        self.add_output("e", DatatypeId.FLOAT)


class InfinityConstantNode(BaseNode):
    node_class_id = 87
    node_classname = "Infinity"

    def initialize(self):
        self.add_output("inf", DatatypeId.FLOAT)