from ..values import DatatypeId
from ..base_node import BaseNode


class TimeNode(BaseNode):
    node_class_id = 71
    node_classname = "Time"

    def initialize(self):
        self.add_output("time", DatatypeId.FLOAT)


class TicknumberNode(BaseNode):
    node_class_id = 72
    node_classname = "Ticknumber"

    def initialize(self):
        self.add_output("ticknumber", DatatypeId.INTEGER)


class StorageNode(BaseNode):
    node_class_id = 73
    node_classname = "Storage"

    def initialize(self):
        self.add_input("input", DatatypeId.FLOAT)
        self.add_output("output", DatatypeId.FLOAT)
        self.add_state("storage", DatatypeId.FLOAT)


class EventToIntNode(BaseNode):
    node_class_id = 81
    node_classname = "Event To Int"

    def initialize(self):
        self.add_input("event", DatatypeId.EVENT)
        self.add_output("occurrences", DatatypeId.INTEGER)


class EventToBoolNode(BaseNode):
    node_class_id = 82
    node_classname = "Event To Bool"

    def initialize(self):
        self.add_input("event", DatatypeId.EVENT)
        self.add_output("has occurences", DatatypeId.BOOLEAN)


class IntToEventNode(BaseNode):
    node_class_id = 83
    node_classname = "Int To Event"

    def initialize(self):
        self.add_input("occurrences", DatatypeId.INTEGER)
        self.add_output("event", DatatypeId.EVENT)


class GlobalResetEventNode(BaseNode):
    node_class_id = 84
    node_classname = "Global Reset"

    def initialize(self):
        self.add_output("reset", DatatypeId.EVENT)
