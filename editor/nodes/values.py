from editor.base_node import BaseNode
from common import model

class BooleanValueNode(model.nodes.BooleanValueNode, BaseNode):
    pass


class IntegerValueNode(model.nodes.IntegerValueNode, BaseNode):
    pass


class FloatValueNode(model.nodes.FloatValueNode, BaseNode):
    pass


class ColorValueNode(model.nodes.ColorValueNode, BaseNode):
    pass


class VariableReferenceValueNode(model.nodes.VariableReferenceValueNode, BaseNode):
    pass


class Vector2dValueNode(model.nodes.Vector2dValueNode, BaseNode):
    pass


class Vector3dValueNode(model.nodes.Vector3dValueNode, BaseNode):
    pass


class EventValueNode(model.nodes.EventValueNode, BaseNode):
    pass
