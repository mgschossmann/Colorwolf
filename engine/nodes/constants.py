import math
from engine import values
from engine.base_node import BaseNode
from common import model


class PiConstantNode(model.nodes.PiConstantNode, BaseNode):
    def function(self, instance, fn_context):
        instance.set_output(0, fn_context, values.Float(math.pi))

    def collect_operations_for_instance(self, prog, instance):
        pass    # always const (as there are no inputs)


class EConstantNode(model.nodes.EConstantNode, BaseNode):
    def function(self, instance, fn_context):
        instance.set_output(0, fn_context, values.Float(math.e))

    def collect_operations_for_instance(self, prog, instance):
        pass    # always const (as there are no inputs)


class InfinityConstantNode(model.nodes.InfinityConstantNode, BaseNode):
    def function(self, instance, fn_context):
        instance.set_output(0, fn_context, values.Float(math.inf))

    def collect_operations_for_instance(self, prog, instance):
        pass    # always const (as there are no inputs)