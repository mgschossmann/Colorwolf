from editor.base_node import BaseNode
from common import model


class TimeNode(model.nodes.TimeNode, BaseNode):
    pass


class TicknumberNode(model.nodes.TicknumberNode, BaseNode):
    pass


class StorageNode(model.nodes.StorageNode, BaseNode):
    pass


class EventToIntNode(model.nodes.EventToIntNode, BaseNode):
    pass


class EventToBoolNode(model.nodes.EventToBoolNode, BaseNode):
    pass


class IntToEventNode(model.nodes.IntToEventNode, BaseNode):
    pass


class GlobalResetEventNode(model.nodes.GlobalResetEventNode, BaseNode):
    pass
