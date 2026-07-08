from ..values import DatatypeId
from ..base_node import BaseNode


class NumberViewerNode(BaseNode):
    node_class_id = 20
    node_classname = "Number Viewer"

    def initialize(self):
        self.add_input("numbers", DatatypeId.FLOAT, 0)
        self.add_feedback("numbers", DatatypeId.FLOAT)

class ColorViewerNode(BaseNode):
    node_class_id = 21
    node_classname = "Color Viewer"

    def initialize(self):
        self.add_input("colors", DatatypeId.RGB_COLOR, 1.0, 1.0, 1.0)
        self.add_feedback("colors", DatatypeId.RGB_COLOR)

class TypeViewerNode(BaseNode):
    node_class_id = 49
    node_classname = "Type Viewer"

    def initialize(self):
        self.add_input("value", DatatypeId.FLOAT, 0)