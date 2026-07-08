from editor.base_node import BaseNode
from common import model


class IntegrateNode(model.nodes.IntegrateNode, BaseNode):
    pass


class TappedTimerNode(model.nodes.TappedTimerNode, BaseNode):
    pass


class SlopeLimiterNode(model.nodes.SlopeLimiterNode, BaseNode):
    pass


class DifferentiateNode(model.nodes.DifferentiateNode, BaseNode):
    pass
