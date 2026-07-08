from editor.base_node import BaseNode
from common import model


class CombineRgbNode(model.nodes.CombineRgbNode, BaseNode):
    pass


class SplitRgbNode(model.nodes.SplitRgbNode, BaseNode):
    pass


class CombineHsvNode(model.nodes.CombineHsvNode, BaseNode):
    pass


class SplitHsvNode(model.nodes.SplitHsvNode, BaseNode):
    pass


class MixColorsNode(model.nodes.MixColorsNode, BaseNode):
    pass
