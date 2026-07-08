from ..values import DatatypeId
from ..base_node import BaseNode


class BooleanValueNode(BaseNode):
    node_class_id = 45
    node_classname = "Boolean"

    def initialize(self):
        self.add_input("value", DatatypeId.BOOLEAN)
        self.add_output("value", DatatypeId.BOOLEAN)


class IntegerValueNode(BaseNode):
    node_class_id = 46
    node_classname = "Integer"

    def initialize(self):
        self.add_input("value", DatatypeId.INTEGER)
        self.add_output("value", DatatypeId.INTEGER)


class FloatValueNode(BaseNode):
    node_class_id = 47
    node_classname = "Float"

    def initialize(self):
        self.add_input("value", DatatypeId.FLOAT)
        self.add_output("value", DatatypeId.FLOAT)


class ColorValueNode(BaseNode):
    node_class_id = 48
    node_classname = "Color"

    def initialize(self):
        self.add_input("value", DatatypeId.RGB_COLOR, 1.0, 1.0, 1.0)
        self.add_output("value", DatatypeId.RGB_COLOR)


class VariableReferenceValueNode(BaseNode):
    node_class_id = 50
    node_classname = "Variable Reference"

    def initialize(self):
        self.add_const_input("variable", DatatypeId.VARIABLE_REFERENCE)
        self.add_output("reference", DatatypeId.VARIABLE_REFERENCE)


class Vector2dValueNode(BaseNode):
    node_class_id = 79
    node_classname = "2D Vector"

    def initialize(self):
        self.add_input("value", DatatypeId.VECTOR_2D)
        self.add_output("value", DatatypeId.VECTOR_2D)


class Vector3dValueNode(BaseNode):
    node_class_id = 80
    node_classname = "3D Vector"

    def initialize(self):
        self.add_input("value", DatatypeId.VECTOR_3D)
        self.add_output("value", DatatypeId.VECTOR_3D)


class EventValueNode(BaseNode):
    node_class_id = 59
    node_classname = "Event"

    def initialize(self):
        self.add_input("value", DatatypeId.EVENT)
        self.add_output("value", DatatypeId.EVENT)
