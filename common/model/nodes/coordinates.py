from ..values import DatatypeId
from ..base_node import BaseNode


class RadToDegNode(BaseNode):
    node_class_id = 11
    node_classname = "Rad2Deg"
    deprecated = True

    def initialize(self):
        self.add_input("radians", DatatypeId.FLOAT, 0)
        self.add_output("degrees", DatatypeId.FLOAT)

class DegToRadNode(BaseNode):
    node_class_id = 12
    node_classname = "Deg2Rad"
    deprecated = True

    def initialize(self):
        self.add_input("degrees", DatatypeId.FLOAT, 0)
        self.add_output("radians", DatatypeId.FLOAT)


class CartesianToPolarNode(BaseNode):
    node_class_id = 13
    node_classname = "Cartesian to Polar"

    def initialize(self):
        self.add_input("x", DatatypeId.FLOAT, 0)
        self.add_input("y", DatatypeId.FLOAT, 0)
        self.add_output("angle", DatatypeId.FLOAT)
        self.add_output("distance", DatatypeId.FLOAT)


class PolarToCartesianNode(BaseNode):
    node_class_id = 14
    node_classname = "Polar to Cartesian"

    def initialize(self):
        self.add_input("angle", DatatypeId.FLOAT, 0)
        self.add_input("distance", DatatypeId.FLOAT, 0)
        self.add_output("x", DatatypeId.FLOAT)
        self.add_output("y", DatatypeId.FLOAT)
