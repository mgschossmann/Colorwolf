from engine import values
from engine import node_functions
from engine.base_node import BaseNode
from common import model


class TimeNode(model.nodes.TimeNode, BaseNode):
    def function(self, instance, fn_context):
        instance.set_output(0, fn_context, values.Float(fn_context.context.main_loop.current_monotonic_time))

    def collect_operations_for_instance(self, prog, instance):
        time = prog.hidden_time_variable.nsvm_read(prog)
        instance.outputs[0].set_nsvm_bundle(prog, time)

    def deduce_constnesses(self, instance, input_constnesses):
        if len(input_constnesses) != 0:
            raise ValueError("TimeNode.deduce_constnesses expects len(input_constnesses) = 0")
        return [False]


class TicknumberNode(model.nodes.TicknumberNode, BaseNode):
    def function(self, instance, fn_context):
        ticknumber = int(fn_context.context.main_loop.ticknumber)
        instance.set_output(0, fn_context, values.Integer(ticknumber))

    def collect_operations_for_instance(self, prog, instance):
        ticknumber = prog.hidden_ticknumber_variable.nsvm_read(prog)
        instance.outputs[0].set_nsvm_bundle(prog, ticknumber)

    def deduce_constnesses(self, instance, input_constnesses):
        if len(input_constnesses) != 0:
            raise ValueError("TicknumberNode.deduce_constnesses expects len(input_constnesses) = 0")
        return [False]


class StorageNode(model.nodes.StorageNode, BaseNode):
    def function(self, instance, fn_context):
        new_value = instance.get_input(0, fn_context)
        old_value = instance.get_state(0, fn_context).clone()
        instance.set_output(0, fn_context, old_value)
        instance.set_state(0, fn_context, new_value)

    def collect_operations_for_instance(self, prog, instance):
        old_bundle = instance.states[0].nsvm_read(prog)
        new_bundle = instance.inputs[0].get_nsvm_bundle(prog)
        instance.outputs[0].set_nsvm_bundle(old_bundle)
        instance.states[0].nsvm_write(new_bundle)

    def deduce_constnesses(self, instance, input_constnesses):
        if len(input_constnesses) != 1:
            raise ValueError("StorageNode.deduce_constnesses expects len(input_constnesses) = 0")
        return [False]

    def generate_functions(self):
        store_function = node_functions.StorageNodeStoreFunction(self)
        load_function = node_functions.StorageNodeLoadFunction(self)
        self.functions = [store_function, load_function]
        store_function.sources = self.inputs[:]
        load_function.sinks = self.outputs[:]


class EventToIntNode(model.nodes.EventToIntNode, BaseNode):
    def function(self, instance, fn_context):
        occurrences = instance.get_input(0, fn_context).count
        instance.set_output(0, fn_context, values.Integer(occurrences))

    def collect_operations_for_instance(self, prog, instance):
        occurrences = instance.inputs[0].get_nsvm_bundle(prog).count
        instance.outputs[0].set_nsvm_bundle(prog, values.Integer.wbundle(occurrences))

    def deduce_constnesses(self, instance, input_constnesses):
        if len(input_constnesses) != 1:
            raise ValueError("EventToIntNode.deduce_constnesses expects len(input_constnesses) = 0")
        return [False]


class EventToBoolNode(model.nodes.EventToBoolNode, BaseNode):
    def function(self, instance, fn_context):
        occurences = instance.get_input(0, fn_context).count
        instance.set_output(0, fn_context, values.Boolean(bool(occurences)))

    def collect_operations_for_instance(self, prog, instance):
        occurrences = instance.inputs[0].get_nsvm_bundle(prog).count
        has_occurences = prog.cmpLessInt(prog.load_int_constant(0), occurrences)
        instance.outputs[0].set_nsvm_bundle(prog, values.Boolean.wbundle(has_occurences))

    def deduce_constnesses(self, instance, input_constnesses):
        if len(input_constnesses) != 1:
            raise ValueError("EventToBoolNode.deduce_constnesses expects len(input_constnesses) = 0")
        return [False]


class IntToEventNode(model.nodes.IntToEventNode, BaseNode):
    def function(self, instance, fn_context):
        occurrences = instance.get_input(0, fn_context).value
        instance.set_output(0, fn_context, values.Event(occurrences))

    def collect_operations_for_instance(self, prog, instance):
        occurrences = instance.inputs[0].get_nsvm_bundle(prog).value
        instance.outputs[0].set_nsvm_bundle(prog, values.Event.wbundle(occurrences))

    def deduce_constnesses(self, instance, input_constnesses):
        if len(input_constnesses) != 1:
            raise ValueError("IntToEventNode.deduce_constnesses expects len(input_constnesses) = 0")
        return [False]


class GlobalResetEventNode(model.nodes.GlobalResetEventNode, BaseNode):
    def function(self, instance, fn_context):
        reset = fn_context.context.main_loop.hidden_global_reset_event_variable.values[0]
        instance.set_output(0, fn_context, reset)

    def collect_operations_for_instance(self, prog, instance):
        reset = prog.hidden_global_reset_event_variable.nsvm_read(prog)
        instance.outputs[0].set_nsvm_bundle(prog, reset)

    def deduce_constnesses(self, instance, input_constnesses):
        if len(input_constnesses) != 0:
            raise ValueError("GlobalResetEventNode.deduce_constnesses expects len(input_constnesses) = 0")
        return [False]
