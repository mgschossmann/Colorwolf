from engine import values
from engine.base_node import BaseNode
from common import model


class EventCounterNode(model.nodes.EventCounterNode, BaseNode):
    def function(self, instance, fn_context):
        count = instance.get_state(0, fn_context).value
        count += instance.get_input(0, fn_context).count
        count -= instance.get_input(1, fn_context).count

        rst_event = instance.get_input(2, fn_context).count

        if rst_event > 0:
            count = 0

        instance.set_state(0, fn_context, values.Integer(count))
        instance.set_output(0, fn_context, values.Integer(count))

    def collect_operations_for_instance(self, prog, instance):
        count = instance.states[0].get_nsvm_bundle(prog).value

        increment = instance.inputs[0].get_nsvm_bundle(prog).count
        decrement = instance.inputs[1].get_nsvm_bundle(prog).count
        rst_event = instance.inputs[2].get_nsvm_bundle(prog).count

        new_count = prog.choose_int(
            prog.cmpLessInt(prog.load_int_constant(0), rst_event),
            prog.load_int_constant(0),
            count + increment - decrement
        )

        instance.states[0].set_nsvm_bundle(prog, values.Integer.wbundle(new_count))
        instance.outputs[0].set_nsvm_bundle(prog, values.Integer.wbundle(new_count))


    def deduce_constnesses(self, instance, input_constnesses):
        if len(input_constnesses) != 3:
            raise ValueError("EventCounterNode.deduce_constnesses expects len(input_constnesses) = 2")
        return [False]

    preset_multiplicities = BaseNode.raw_preset_multiplicities


class TriggerNode(model.nodes.TriggerNode, BaseNode):
    def function(self, instance, fn_context):
        inp = instance.get_input(0, fn_context).value
        set_threshold = instance.get_input(1, fn_context).value
        reset_threshold = instance.get_input(2, fn_context).value

        if set_threshold < reset_threshold:
            set_threshold, reset_threshold = reset_threshold, set_threshold

        state = instance.get_state(0, fn_context).value

        set_event = 0
        reset_event = 0

        if inp >= set_threshold and not state:
            set_event = 1
            state = True

        if inp < reset_threshold and state:
            reset_event = 1
            state = False

        instance.set_state(0, fn_context, values.Boolean(state))
        instance.set_output(0, fn_context, values.Boolean(state))
        instance.set_output(1, fn_context, values.Event(set_event))
        instance.set_output(2, fn_context, values.Event(reset_event))

    def collect_operations_for_instance(self, prog, instance):
        inp = instance.inputs[0].get_nsvm_bundle(prog).value
        set_threshold = instance.inputs[1].get_nsvm_bundle(prog).value
        reset_threshold = instance.inputs[2].get_nsvm_bundle(prog).value


        perform_swap = set_threshold < reset_threshold
        swapped_set_threshold = prog.choose_wvalue(instance._datatype.nsvm_datatypes[0], perform_swap, reset_threshold, set_threshold)
        swapped_reset_threshold = prog.choose_wvalue(instance._datatype.nsvm_datatypes[0], perform_swap, set_threshold, reset_threshold)
        set_threshold, reset_threshold = swapped_set_threshold, swapped_reset_threshold

        last_state = instance.states[0].get_nsvm_bundle(prog).value

        input_greatereq_set_threshold = inp >= set_threshold 
        input_less_reset_threshold = inp < reset_threshold
        

        set_event = prog.boolAnd(input_greatereq_set_threshold, prog.boolNot(last_state))
        reset_event = prog.boolAnd(input_less_reset_threshold, last_state)

        new_state = prog.boolXor(last_state, prog.boolOr(set_event, reset_event))

        instance.states[0].set_nsvm_bundle(prog, values.Boolean.wbundle(new_state))
        instance.outputs[0].set_nsvm_bundle(prog, values.Boolean.wbundle(new_state))
        instance.outputs[1].set_nsvm_bundle(prog, values.Event.wbundle(set_event))
        instance.outputs[2].set_nsvm_bundle(prog, values.Event.wbundle(reset_event))


    deduce_datatypes_helper = BaseNode.generate_deduce_datatypes_for_homogenously_typed_node([
        values.Integer,
        values.Float
    ])

    def deduce_datatypes(self, instance, input_datatypes):
        datatype = self.deduce_datatypes_helper(instance, input_datatypes)
        if datatype is not None:
            return [values.Boolean, values.Event, values.Event]

    def set_datatypes(self, instance, input_datatypes, output_datatypes):
        instance._datatype = self.deduce_datatypes_helper(instance, input_datatypes)[0]

        for input, input_datatype in zip(instance.inputs, input_datatypes):
            input.set_cast_function(instance._datatype, input_datatype)

        instance.outputs[0].set_datatype(values.Boolean)
        instance.outputs[1].set_datatype(values.Event)
        instance.outputs[2].set_datatype(values.Event)

    preset_multiplicities = BaseNode.raw_preset_multiplicities
