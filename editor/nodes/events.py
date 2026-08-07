from .bases import BaseNode
from common import model


class EventCounterNode(model.nodes.EventCounterNode, BaseNode):
    pass


class TriggerNode(model.nodes.TriggerNode, BaseNode):
    pass
