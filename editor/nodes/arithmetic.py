from editor.base_node import BaseNode
from common import model


class AddNode(model.nodes.AddNode, BaseNode):
    pass


class SubtractNode(model.nodes.SubtractNode, BaseNode):
    pass


class MultiplyNode(model.nodes.MultiplyNode, BaseNode):
    pass

class DivideNode(model.nodes.DivideNode, BaseNode):
    pass


class ModuloNode(model.nodes.ModuloNode, BaseNode):
    pass
