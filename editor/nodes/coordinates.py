from editor.base_node import BaseNode
from common import model


class RadToDegNode(model.nodes.RadToDegNode, BaseNode):
    pass

class DegToRadNode(model.nodes.DegToRadNode, BaseNode):
    pass


class CartesianToPolarNode(model.nodes.CartesianToPolarNode, BaseNode):
    pass


class PolarToCartesianNode(model.nodes.PolarToCartesianNode, BaseNode):
    pass
