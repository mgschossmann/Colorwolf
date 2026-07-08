from editor.base_node import BaseNode
from common import model


class NegateNode(model.nodes.NegateNode, BaseNode):
    pass
    

class CompareGreaterThanNode(model.nodes.CompareGreaterThanNode, BaseNode):
    pass


class CompareLessThanNode(model.nodes.CompareLessThanNode, BaseNode):
    pass


class CompareGreaterEqualNode(model.nodes.CompareGreaterEqualNode, BaseNode):
    pass


class CompareLessEqualNode(model.nodes.CompareLessEqualNode, BaseNode):
    pass


class CompareEqualNode(model.nodes.CompareEqualNode, BaseNode):
    pass


class ChoiceNode(model.nodes.ChoiceNode, BaseNode):
    pass
