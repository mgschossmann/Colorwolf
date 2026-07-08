from ..values import DatatypeId
from ..base_node import BaseNode


class IntegrateNode(BaseNode):
    node_class_id = 18
    node_classname = "Integrate"
    deprecated = True

    def initialize(self):
        self.add_input("input", DatatypeId.FLOAT, 0)
        self.add_input("reset value", DatatypeId.FLOAT, 0)
        self.add_input("reset by level", DatatypeId.BOOLEAN)
        self.add_input("reset by event", DatatypeId.EVENT)
        self.add_output("value", DatatypeId.FLOAT)
        self.add_state("value", DatatypeId.FLOAT, 0.0)
        self.add_state("last_time", DatatypeId.FLOAT, 0, force_single=True)
        self.add_state("last_time_valid", DatatypeId.BOOLEAN, False, force_single=True)


class TappedTimerNode(BaseNode):
    node_class_id = 61
    node_classname = "Timer"
    deprecated = True

    def initialize(self):
        self.add_input("tap1", DatatypeId.EVENT)
        self.add_input("tap2", DatatypeId.EVENT)
        #self.add_input("reset", DatatypeId.EVENT)

        self.add_input("bpm", DatatypeId.FLOAT, 140)
        self.add_input("set_bpm", DatatypeId.EVENT)

        self.add_output("time", DatatypeId.FLOAT)
        self.add_output("bar", DatatypeId.EVENT)
        self.add_output("beat", DatatypeId.EVENT)
        self.add_output("bpm", DatatypeId.FLOAT)
        #self.add_output("beats/bar", DatatypeId.INTEGER)

        self.add_state("tap_state", DatatypeId.INTEGER, -1)      # time of last beat
        self.add_state("last_tap1", DatatypeId.FLOAT, 0.0)       # absolute time of last tap1
        self.add_state("beat_duration", DatatypeId.FLOAT, 60/140)
        self.add_state("time", DatatypeId.FLOAT, 0.0)

        self.add_state("last_time", DatatypeId.FLOAT, 0, force_single=True)
        self.add_state("last_time_valid", DatatypeId.BOOLEAN, False, force_single=True)

        #self.add_state("beats/bar", DatatypeId.INTEGER, 4)


class SlopeLimiterNode(BaseNode):
    node_class_id = 66
    node_classname = "Slope Limiter"
    deprecated = True

    def initialize(self):
        self.add_input("input", DatatypeId.FLOAT, 0)
        self.add_input("max slope", DatatypeId.FLOAT, 1)
        self.add_input("min slope", DatatypeId.FLOAT, -1)
        self.add_input("instant reset", DatatypeId.EVENT)
        self.add_output("value", DatatypeId.FLOAT)
        self.add_state("value", DatatypeId.FLOAT, 0.0)
        self.add_state("last_time", DatatypeId.FLOAT, 0, force_single=True)
        self.add_state("last_time_valid", DatatypeId.BOOLEAN, False, force_single=True)


class DifferentiateNode(BaseNode):
    node_class_id = 67
    node_classname = "Differentiate"
    deprecated = True

    def initialize(self):
        self.add_input("input", DatatypeId.FLOAT, 0)
        self.add_output("derivative", DatatypeId.FLOAT)
        self.add_state("last_input", DatatypeId.FLOAT, 0.0)
        self.add_state("last_time", DatatypeId.FLOAT, 0, force_single=True)
        self.add_state("last_time_valid", DatatypeId.BOOLEAN, False, force_single=True)
