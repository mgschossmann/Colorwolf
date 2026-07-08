import math
from engine import values
from engine.base_node import BaseNode
from .bases import TimeAwareNode
from common import model


class IntegrateNode(model.nodes.IntegrateNode, TimeAwareNode):
    time_state_indices = {
        "last_time": 1,
        "last_time_valid": 2,
    }

    def function(self, instance, fn_context):
        inp = instance.get_input(0, fn_context).value
        rst_val = instance.get_input(1, fn_context).value
        rst_level = instance.get_input(2, fn_context).value
        rst_event = instance.get_input(3, fn_context).count

        value = instance.get_state(0, fn_context).value

        value += instance.time_diff * inp

        if rst_level:
            value = rst_val
        if rst_event > 0:
            value = rst_val

        instance.set_state(0, fn_context, values.Float(value))
        instance.set_output(0, fn_context, values.Float(value))

    def nsvm_function(self, prog, instance, time_diff, current_time):
        inp = instance.inputs[0].get_nsvm_bundle(prog).value
        rst_val = instance.inputs[1].get_nsvm_bundle(prog).value
        rst_level = instance.inputs[2].get_nsvm_bundle(prog).value
        rst_event = instance.inputs[3].get_nsvm_bundle(prog).count

        old_value = instance.states[0].get_nsvm_bundle(prog).value

        perform_reset = prog.boolOr(
            rst_level,
            prog.cmpLessInt(prog.load_int_constant(0), rst_event)
        )

        new_value = prog.choose_double(
            perform_reset,
            rst_val,
            prog.addDouble(old_value, prog.mulDouble(time_diff, inp))
        )

        instance.states[0].set_nsvm_bundle(prog, values.Float.wbundle(new_value))
        instance.outputs[0].set_nsvm_bundle(prog, values.Float.wbundle(new_value))

    def deduce_constnesses(self, instance, input_constnesses):
        if len(input_constnesses) != 4:
            raise ValueError("IntegrateNode.deduce_constnesses expects len(input_constnesses) = 4")
        return [False]

    def multi_instance_preconst_function(self, instance, context):
        pass    # prevent unwanted updates during precompile

    preset_multiplicities = BaseNode.raw_preset_multiplicities


class TappedTimerNode(model.nodes.TappedTimerNode, TimeAwareNode):
    time_state_indices = {
        "last_time": 4,
        "last_time_valid": 5,
    }
        
    def init_instance(self, instance):
        super().init_instance(instance)
        instance.last_abstime_valid = False
        instance.last_abstime = 0.0

    def function(self, instance, fn_context):

        tap1 = instance.get_input(0, fn_context).count
        tap2 = instance.get_input(1, fn_context).count

        new_bpm = instance.get_input(2, fn_context).value
        set_bpm = instance.get_input(3, fn_context).count

        tap_state = instance.get_state(0, fn_context).value
        last_tap1 = instance.get_state(1, fn_context).value
        beat_duration = instance.get_state(2, fn_context).value
        time = instance.get_state(3, fn_context).value
        #beats_bar = instance.get_state(3, fn_context).value

        last_time = time

        time_reset = False

        if set_bpm > 0:
            beat_duration = 60/new_bpm

        if tap1 + tap2 > 1:
            pass
        else:
            if tap1 > 0:
                tap_state = 0
                last_tap1 = instance.current_time
            elif tap2 > 0:
                if tap_state >= 0:
                    tap_state += 1
                    beat_duration = (instance.current_time - last_tap1) / tap_state
                    time = tap_state
                    time_reset = True

        if not time_reset:
            time += instance.time_diff * (1/beat_duration)

            num_beats = math.floor(time) - math.floor(last_time)
        else:
            num_beats = 1
        #num_bars = math.floor(instance.current_time) - math.floor(instance.last_abstime)

        instance.set_output(0, fn_context, values.Float(time))                   #time
        instance.set_output(1, fn_context, values.Event(0))                      #bar
        instance.set_output(2, fn_context, values.Event(num_beats))              #beat
        instance.set_output(3, fn_context, values.Float(60/beat_duration))       #bpm
        #instance.set_output(0, fn_context, values.Integer(beats_bar))           #beats/bar

        instance.set_state(0, fn_context, values.Integer(tap_state))
        instance.set_state(1, fn_context, values.Float(last_tap1))
        instance.set_state(2, fn_context, values.Float(beat_duration))
        instance.set_state(3, fn_context, values.Float(time))
        #instance.set_state(2, fn_context, values.Float(beats_bar))

    def nsvm_function(self, prog, instance, time_diff, current_time):

        tap1 = instance.inputs[0].get_nsvm_bundle(prog).count
        tap2 = instance.inputs[1].get_nsvm_bundle(prog).count

        new_bpm = instance.inputs[2].get_nsvm_bundle(prog).value
        set_bpm = instance.inputs[3].get_nsvm_bundle(prog).count

        tap_state = instance.states[0].get_nsvm_bundle(prog).value
        last_tap1 = instance.states[1].get_nsvm_bundle(prog).value
        beat_duration = instance.states[2].get_nsvm_bundle(prog).value
        time = instance.states[3].get_nsvm_bundle(prog).value
        #beats_bar = instance.states[3].get_nsvm_bundle(prog).value

        last_time = time

        beat_duration = prog.choose_double(
            prog.boolAnd(prog.cmpLessInt(prog.load_int_constant(0), set_bpm), (prog.load_double_constant(0.0) < new_bpm)),
            prog.divDouble(prog.load_double_constant(60), new_bpm),
            beat_duration
        )

        tap_valid = ((tap1 + tap2) <= prog.load_int_constant(1))
        tap1_occured = (tap1 > prog.load_int_constant(0))
        tap2_occured = (tap2 > prog.load_int_constant(0))

        non_initial_tapstate = (tap_state >= prog.load_int_constant(0))

        tap_state_new = prog.choose_int(
            tap_valid,
            prog.choose_int(
                tap1_occured,
                prog.load_int_constant(0),
                prog.choose_int(
                    tap2_occured,
                    prog.choose_int(
                        non_initial_tapstate,
                        tap_state + prog.load_int_constant(1),
                        tap_state
                    ),
                    tap_state
                )
            ),
            tap_state
        )


        last_tap1_new = prog.choose_double(
            tap_valid,
            prog.choose_double(
                tap1_occured,
                current_time,
                last_tap1
            ),
            last_tap1
        )

        beat_duration_new = prog.choose_double(
            tap_valid,
            prog.choose_double(
                tap2_occured,
                prog.choose_double(
                    non_initial_tapstate,
                    prog.divDouble((current_time - last_tap1), prog.intToDouble(tap_state_new)),
                    beat_duration
                ),
                beat_duration
            ),
            beat_duration
        )

        time_new = prog.choose_double(
            tap_valid,
            prog.choose_double(
                tap2_occured,
                prog.choose_double(
                    non_initial_tapstate,
                    prog.intToDouble(tap_state_new),
                    time
                ),
                time
            ),
            time
        )

        time_reset = prog.boolAnd(tap_valid, prog.boolAnd(tap2_occured, non_initial_tapstate))

        time_new_new = prog.choose_double(
            time_reset,
            time_new,
            time_new + time_diff * prog.divDouble(prog.load_double_constant(1.0), beat_duration)
        )

        num_beats = prog.choose_int(
            time_reset,
            prog.load_int_constant(1),
            prog.floor(time_new_new) - prog.floor(last_time)
        )

        #num_bars = math.floor(instance.current_time) - math.floor(instance.last_abstime)


        instance.outputs[0].set_nsvm_bundle(prog, values.Float.wbundle(time_new_new))
        instance.outputs[1].set_nsvm_bundle(prog, values.Event.wbundle(prog.load_int_constant(0)))
        instance.outputs[2].set_nsvm_bundle(prog, values.Event.wbundle(num_beats))
        instance.outputs[3].set_nsvm_bundle(prog, values.Float.wbundle(prog.divDouble(prog.load_double_constant(60), beat_duration_new)))
        #instance.outputs[0].set_nsvm_bundle(prog, values.Integer.wbundle(beats_bar))


        instance.states[0].set_nsvm_bundle(prog, values.Integer.wbundle(tap_state_new))
        instance.states[1].set_nsvm_bundle(prog, values.Float.wbundle(last_tap1_new))
        instance.states[2].set_nsvm_bundle(prog, values.Float.wbundle(beat_duration_new))
        instance.states[3].set_nsvm_bundle(prog, values.Float.wbundle(time_new_new))
        #instance.states[2].set_nsvm_bundle(prog, values.Float.wbundle(beats_bar))


    def deduce_constnesses(self, instance, input_constnesses):
        if len(input_constnesses) != 4:
            raise ValueError("TappedTimerNode.deduce_constnesses expects len(input_constnesses) = 4")
        return [False, False, False, False]

    def multi_instance_preconst_function(self, instance, context):
        pass    # prevent unwanted updates during precompile

    preset_multiplicities = BaseNode.raw_preset_multiplicities


class SlopeLimiterNode(model.nodes.SlopeLimiterNode, TimeAwareNode):
    time_state_indices = {
        "last_time": 1,
        "last_time_valid": 2,
    }

    def function(self, instance, fn_context):
        in_value = instance.get_input(0, fn_context).value
        max_slope = instance.get_input(1, fn_context).value
        min_slope = instance.get_input(2, fn_context).value
        rst_event = instance.get_input(3, fn_context).count

        value = instance.get_state(0, fn_context).value

        change = in_value - value

        limited_change = min(max_slope*instance.time_diff, max(min_slope*instance.time_diff, change))

        value += limited_change

        if rst_event > 0:
            value = in_value

        instance.set_state(0, fn_context, values.Float(value))
        instance.set_output(0, fn_context, values.Float(value))

    def nsvm_function(self, prog, instance, time_diff, current_time):
        in_value = instance.inputs[0].get_nsvm_bundle(prog).value
        max_slope = instance.inputs[1].get_nsvm_bundle(prog).value
        min_slope = instance.inputs[2].get_nsvm_bundle(prog).value
        rst_event = instance.inputs[3].get_nsvm_bundle(prog).count

        old_value = instance.states[0].get_nsvm_bundle(prog).value

        change = prog.subDouble(in_value, old_value)

        limited_change = prog.minDouble(
            prog.mulDouble(max_slope, time_diff),
            prog.maxDouble(
                prog.mulDouble(min_slope, time_diff),
                change
            )
        )

        perform_reset = prog.cmpLessInt(prog.load_int_constant(0), rst_event)

        new_value = prog.choose_double(
            perform_reset,
            in_value,
            prog.addDouble(old_value, limited_change)
        )

        instance.states[0].set_nsvm_bundle(prog, values.Float.wbundle(new_value))
        instance.outputs[0].set_nsvm_bundle(prog, values.Float.wbundle(new_value))

    def deduce_constnesses(self, instance, input_constnesses):
        if len(input_constnesses) != 4:
            raise ValueError("IntegrateNode.deduce_constnesses expects len(input_constnesses) = 4")
        return [False]

    def multi_instance_preconst_function(self, instance, context):
        pass    # prevent unwanted updates during precompile

    preset_multiplicities = BaseNode.raw_preset_multiplicities


class DifferentiateNode(model.nodes.DifferentiateNode, TimeAwareNode):
    time_state_indices = {
        "last_time": 1,
        "last_time_valid": 2,
    }

    def function(self, instance, fn_context):
        value = instance.get_input(0, fn_context).value

        last_value = instance.get_state(0, fn_context).value

        if instance.time_diff > 0:
            derivative = (value - last_value) / instance.time_diff
        else:
            derivative = 0.0

        instance.set_state(0, fn_context, values.Float(value))
        instance.set_output(0, fn_context, values.Float(derivative))

    def nsvm_function(self, prog, instance, time_diff, current_time):
        value = instance.inputs[0].get_nsvm_bundle(prog).value

        last_value = instance.states[0].get_nsvm_bundle(prog).value

        derivative = prog.choose_double(
            prog.cmpLessDouble(prog.load_double_constant(0.0), time_diff),
            prog.divDouble(prog.subDouble(value, last_value), time_diff),
            prog.load_double_constant(0.0)
        )

        instance.states[0].set_nsvm_bundle(prog, values.Float.wbundle(value))
        instance.outputs[0].set_nsvm_bundle(prog, values.Float.wbundle(derivative))

    def deduce_constnesses(self, instance, input_constnesses):
        if len(input_constnesses) != 1:
            raise ValueError("DifferentiateNode.deduce_constnesses expects len(input_constnesses) = 1")
        return [False]

    def multi_instance_preconst_function(self, instance, context):
        pass    # prevent unwanted updates during precompile

    preset_multiplicities = BaseNode.raw_preset_multiplicities
