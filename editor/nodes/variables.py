from editor.base_node import BaseNode
from common import model


class InputNode(model.nodes.InputNode, BaseNode):
    pass


class OutputNode(model.nodes.OutputNode, BaseNode):
    pass


class IndexedInputNode(model.nodes.IndexedInputNode, BaseNode):
    pass


class IndexedOutputNode(model.nodes.IndexedOutputNode, BaseNode):
    pass


class VariableLengthNode(model.nodes.VariableLengthNode, BaseNode):
    pass
