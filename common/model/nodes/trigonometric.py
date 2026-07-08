from ..values import DatatypeId
from ..base_node import BaseNode


class SineNode(BaseNode):
    node_class_id = 5
    node_classname = "Sine"

    def initialize(self):
        self.add_input("angle", DatatypeId.FLOAT, 0)
        self.add_output("sine", DatatypeId.FLOAT)

class CosineNode(BaseNode):
    node_class_id = 6
    node_classname = "Cosine"

    def initialize(self):
        self.add_input("angle", DatatypeId.FLOAT, 0)
        self.add_output("cosine", DatatypeId.FLOAT)

class TangentNode(BaseNode):
    node_class_id = 7
    node_classname = "Tangent"

    def initialize(self):
        self.add_input("angle", DatatypeId.FLOAT, 0)
        self.add_output("tangent", DatatypeId.FLOAT)

class ArcsineNode(BaseNode):
    node_class_id = 8
    node_classname = "Arcsine"

    def initialize(self):
        self.add_input("sine", DatatypeId.FLOAT, 0)
        self.add_output("angle", DatatypeId.FLOAT)

class ArccosineNode(BaseNode):
    node_class_id = 9
    node_classname = "Arccosine"

    def initialize(self):
        self.add_input("cosine", DatatypeId.FLOAT, 0)
        self.add_output("angle", DatatypeId.FLOAT)

class ArctangentNode(BaseNode):
    node_class_id = 10
    node_classname = "Arctangent"

    def initialize(self):
        self.add_input("tangent", DatatypeId.FLOAT, 0)
        self.add_output("angle", DatatypeId.FLOAT)
