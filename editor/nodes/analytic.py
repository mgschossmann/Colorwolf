from editor.base_node import BaseNode
from common import model


class PowerNode(model.nodes.PowerNode, BaseNode):
    pass


class ExpNode(model.nodes.ExpNode, BaseNode):
    pass


class LogarithmNode(model.nodes.LogarithmNode, BaseNode):
    pass


class NaturalLogarithmNode(model.nodes.NaturalLogarithmNode, BaseNode):
    pass


class Log1pNode(model.nodes.Log1pNode, BaseNode):
    pass
