from ..values import DatatypeId
from ..base_node import BaseNode


class CombineRgbNode(BaseNode):
    node_class_id = 22
    node_classname = "Combine RGB"

    def initialize(self):
        self.add_input("red", DatatypeId.FLOAT, 0)
        self.add_input("green", DatatypeId.FLOAT, 0)
        self.add_input("blue", DatatypeId.FLOAT, 0)
        self.add_output("color", DatatypeId.RGB_COLOR)


class SplitRgbNode(BaseNode):
    node_class_id = 23
    node_classname = "Split RGB"

    def initialize(self):
        self.add_input("color", DatatypeId.RGB_COLOR, 1.0, 1.0, 1.0)
        self.add_output("red", DatatypeId.FLOAT)
        self.add_output("green", DatatypeId.FLOAT)
        self.add_output("blue", DatatypeId.FLOAT)


class CombineHsvNode(BaseNode):
    node_class_id = 39
    node_classname = "Combine HSV"

    def initialize(self):
        self.add_input("hue", DatatypeId.FLOAT, 0)
        self.add_input("saturation", DatatypeId.FLOAT, 0)
        self.add_input("value", DatatypeId.FLOAT, 0)
        self.add_output("color", DatatypeId.RGB_COLOR)


class SplitHsvNode(BaseNode):
    node_class_id = 40
    node_classname = "Split HSV"

    def initialize(self):
        self.add_input("color", DatatypeId.RGB_COLOR, 1.0, 1.0, 1.0)
        self.add_output("hue", DatatypeId.FLOAT)
        self.add_output("saturation", DatatypeId.FLOAT)
        self.add_output("value", DatatypeId.FLOAT)


class MixColorsNode(BaseNode):
    node_class_id = 60
    node_classname = "Mix Colors"
    deprecated = True

    def initialize(self):
        self.add_input("factor", DatatypeId.FLOAT)
        self.add_input("color1", DatatypeId.RGB_COLOR, 1.0, 1.0, 1.0)
        self.add_input("color2", DatatypeId.RGB_COLOR, 1.0, 1.0, 1.0)
        self.add_output("mixed", DatatypeId.RGB_COLOR)