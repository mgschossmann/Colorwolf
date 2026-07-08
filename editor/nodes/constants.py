from editor.base_node import BaseNode
from common import model


class PiConstantNode(model.nodes.PiConstantNode, BaseNode):
    pass


class EConstantNode(model.nodes.EConstantNode, BaseNode):
    pass


class InfinityConstantNode(model.nodes.InfinityConstantNode, BaseNode):
    pass
