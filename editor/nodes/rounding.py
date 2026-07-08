from editor.base_node import BaseNode
from common import model


class RoundNode(model.nodes.RoundNode, BaseNode):
    pass


class FloorNode(model.nodes.FloorNode, BaseNode):
    pass


class CeilNode(model.nodes.CeilNode, BaseNode):
    pass
