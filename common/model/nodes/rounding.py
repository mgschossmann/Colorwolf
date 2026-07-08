from ..values import DatatypeId
from ..base_node import BaseNode


class RoundNode(BaseNode):
    node_class_id = 30
    node_classname = "Round"

    def initialize(self):
        self.add_input("value", DatatypeId.FLOAT, 0)
        self.add_output("rounded", DatatypeId.INTEGER)


class FloorNode(BaseNode):
    node_class_id = 31
    node_classname = "Floor"

    def initialize(self):
        self.add_input("value", DatatypeId.FLOAT, 0)
        self.add_output("floor", DatatypeId.INTEGER)


class CeilNode(BaseNode):
    node_class_id = 32
    node_classname = "Ceil"

    def initialize(self):
        self.add_input("value", DatatypeId.FLOAT, 0)
        self.add_output("ceil", DatatypeId.INTEGER)
