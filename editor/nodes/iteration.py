from editor.base_node import BaseNode
from common import model


class AscendingIntegersNode(model.nodes.AscendingIntegersNode, BaseNode):
    pass


class RandomNode(model.nodes.RandomNode, BaseNode):
    pass


class RandomPermutationNode(model.nodes.RandomPermutationNode, BaseNode):
    pass


class ConcatenateNode(model.nodes.ConcatenateNode, BaseNode):
    pass


class ReverseNode(model.nodes.ReverseNode, BaseNode):
    pass


class ArrayAccessNode(model.nodes.ArrayAccessNode, BaseNode):
    pass


class ArrayReplaceNode(model.nodes.ArrayReplaceNode, BaseNode):
    pass
