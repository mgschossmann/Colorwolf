from ..values import DatatypeId
from ..base_node import BaseNode


class EventCounterNode(BaseNode):
    node_class_id = 58
    node_classname = "Event Counter"
    deprecated = True

    def initialize(self):
        self.add_input("increment", DatatypeId.EVENT)
        self.add_input("decrement", DatatypeId.EVENT)
        self.add_input("reset", DatatypeId.EVENT)
        self.add_output("count", DatatypeId.INTEGER)
        self.add_state("count", DatatypeId.INTEGER)


class TriggerNode(BaseNode):
    node_class_id = 68
    node_classname = "Trigger"
    deprecated = True

    def initialize(self):
        self.add_input("input", DatatypeId.FLOAT, 0)
        self.add_input("set threshold", DatatypeId.FLOAT, 0.9)
        self.add_input("reset threshold", DatatypeId.FLOAT, 0.1)
        self.add_output("state", DatatypeId.BOOLEAN)
        self.add_output("set event", DatatypeId.EVENT)
        self.add_output("reset event", DatatypeId.EVENT)
        self.add_state("last_state", DatatypeId.BOOLEAN, False)
