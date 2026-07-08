from editor.base_node import BaseNode
from common import model


class SineNode(model.nodes.SineNode, BaseNode):
    pass


class CosineNode(model.nodes.CosineNode, BaseNode):
    pass


class TangentNode(model.nodes.TangentNode, BaseNode):
    pass


class ArcsineNode(model.nodes.ArcsineNode, BaseNode):
    pass


class ArccosineNode(model.nodes.ArccosineNode, BaseNode):
    pass


class ArctangentNode(model.nodes.ArctangentNode, BaseNode):
    pass
