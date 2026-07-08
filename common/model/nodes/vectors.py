from ..values import DatatypeId
from ..base_node import BaseNode


class CombineVector2dNode(BaseNode):
    node_class_id = 75
    node_classname = "Combine 2D Vector"

    def initialize(self):
        self.add_input("x", DatatypeId.FLOAT, 0)
        self.add_input("y", DatatypeId.FLOAT, 0)
        self.add_output("vector", DatatypeId.VECTOR_2D)


class CombineVector3dNode(BaseNode):
    node_class_id = 76
    node_classname = "Combine 3D Vector"

    def initialize(self):
        self.add_input("x", DatatypeId.FLOAT, 0)
        self.add_input("y", DatatypeId.FLOAT, 0)
        self.add_input("z", DatatypeId.FLOAT, 0)
        self.add_output("vector", DatatypeId.VECTOR_3D)


class SplitVector2dNode(BaseNode):
    node_class_id = 77
    node_classname = "Split 2D Vector"

    def initialize(self):
        self.add_input("vector", DatatypeId.VECTOR_2D, 0.0, 0.0)
        self.add_output("x", DatatypeId.FLOAT)
        self.add_output("y", DatatypeId.FLOAT)


class SplitVector3dNode(BaseNode):
    node_class_id = 78
    node_classname = "Split 3D Vector"

    def initialize(self):
        self.add_input("vector", DatatypeId.VECTOR_3D, 0.0, 0.0, 0.0)
        self.add_output("x", DatatypeId.FLOAT)
        self.add_output("y", DatatypeId.FLOAT)
        self.add_output("z", DatatypeId.FLOAT)
