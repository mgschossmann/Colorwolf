from engine import values
from engine.base_node import BaseNode
from .bases import CompareNode
from common import model


class NegateNode(model.nodes.NegateNode, BaseNode):
    def function(self, instance, fn_context):
        value = instance.get_input(0, fn_context).value
        instance.set_output(0, fn_context, values.Boolean(not value))

    def collect_operations_for_instance(self, prog, instance):
        value = instance.inputs[0].get_nsvm_bundle(prog).value
        negated = prog.boolNot(value)
        instance.outputs[0].set_nsvm_bundle(prog, values.Boolean.wbundle(negated))


class CompareGreaterThanNode(model.nodes.CompareGreaterThanNode, CompareNode):
    python_function = staticmethod(lambda a, b: a > b)
    nsvm_functions = {
        values.Integer: lambda prog, a, b: prog.cmpLessInt(b, a),
        values.Float: lambda prog, a, b: prog.cmpLessDouble(b, a)
    }


class CompareLessThanNode(model.nodes.CompareLessThanNode, CompareNode):
    python_function = staticmethod(lambda a, b: a < b)
    nsvm_functions = {
        values.Integer: lambda prog, a, b: prog.cmpLessInt(a, b),
        values.Float: lambda prog, a, b: prog.cmpLessDouble(a, b)
    }


class CompareGreaterEqualNode(model.nodes.CompareGreaterEqualNode, CompareNode):
    python_function = staticmethod(lambda a, b: a >= b)
    nsvm_functions = {
        values.Integer: lambda prog, a, b: prog.cmpLessEqualInt(b, a),
        values.Float: lambda prog, a, b: prog.cmpLessEqualDouble(b, a)
    }


class CompareLessEqualNode(model.nodes.CompareLessEqualNode, CompareNode):
    python_function = staticmethod(lambda a, b: a <= b)
    nsvm_functions = {
        values.Integer: lambda prog, a, b: prog.cmpLessEqualInt(a, b),
        values.Float: lambda prog, a, b: prog.cmpLessEqualDouble(a, b)
    }


class CompareEqualNode(model.nodes.CompareEqualNode, CompareNode):
    python_function = staticmethod(lambda a, b: a == b)
    nsvm_functions = {
        values.Integer: lambda prog, a, b: prog.cmpEqualInt(a, b),
        values.Float: lambda prog, a, b: prog.cmpEqualDouble(a, b)
    }


class ChoiceNode(model.nodes.ChoiceNode, BaseNode):
    def function(self, instance, fn_context):
        condition = bool(instance.get_input(0, fn_context).value)
        if_false = instance.get_input(1, fn_context)
        if_true = instance.get_input(2, fn_context)
        chosen = if_true if condition else if_false
        if instance.outputs[0]._datatype is not chosen.__class__:
            chosen = instance.outputs[0]._datatype(chosen.value)
        instance.set_output(0, fn_context, chosen.clone())

    def collect_operations_for_instance(self, prog, instance):
        datatype = instance.outputs[0]._datatype
        condition = instance.inputs[0].get_nsvm_bundle(prog).value
        if_false = instance.inputs[1].get_nsvm_bundle(prog)
        if_true = instance.inputs[2].get_nsvm_bundle(prog)

        wvalues = [
            prog.choose_wvalue(nsvm_datatype, condition, getattr(if_true, field_name), getattr(if_false, field_name))
            for nsvm_datatype, field_name
            in zip(datatype.nsvm_datatypes, datatype.field_names)
        ]

        instance.outputs[0].set_nsvm_bundle(prog, datatype.wbundle(*wvalues))

    def deduce_datatypes(self, instance, input_datatypes):
        if len(input_datatypes) != 3:
            raise ValueError("ChoiceNode.deduce_datatypes expects len(input_datatypes) = 3")

        if not values.Boolean.can_cast_from(input_datatypes[0]):
            return None

        if input_datatypes[1] is input_datatypes[2]:
            return [input_datatypes[1]]

        supported_types = values.all_in_casting_preference_order

        for output_datatype in supported_types:
            if output_datatype.can_cast_from(input_datatypes[1]) and output_datatype.can_cast_from(input_datatypes[2]):
                return [output_datatype]

        return None

    def set_datatypes(self, instance, input_datatypes, output_datatypes):
        output_datatype = self.deduce_datatypes(instance, input_datatypes)[0]

        instance.inputs[0].set_cast_function(values.Boolean, input_datatypes[0])

        for input, input_datatype in zip(instance.inputs[1:], input_datatypes[1:]):
            input.set_cast_function(output_datatype, input_datatype)

        instance.outputs[0].set_datatype(output_datatype)
