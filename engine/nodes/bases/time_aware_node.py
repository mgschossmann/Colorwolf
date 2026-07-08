from engine import values
from engine.base_node import BaseNode

class TimeAwareNode(BaseNode):
    def multi_instance_function(self, instance, context):
        new_time = context.main_loop.current_monotonic_time
        last_time = instance.states[self.time_state_indices["last_time"]].get_value(0).value
        last_time_valid = instance.states[self.time_state_indices["last_time_valid"]].get_value(0).value

        instance.current_time = new_time

        if last_time_valid:
            instance.time_diff = new_time - last_time
        else:
            instance.time_diff = 0
        super().multi_instance_function(instance, context)
        instance.states[self.time_state_indices["last_time"]].set_value(0, values.Float(new_time))
        instance.states[self.time_state_indices["last_time_valid"]].set_value(0, values.Boolean(True))

    def collect_operations_for_instance(self, prog, instance):
        new_time = prog.hidden_time_variable.nsvm_read(prog).value
        last_time = instance.states[self.time_state_indices["last_time"]].get_nsvm_bundle(prog).value
        last_time_valid = instance.states[self.time_state_indices["last_time_valid"]].get_nsvm_bundle(prog).value

        time_diff = prog.choose_double(
            last_time_valid,
            prog.subDouble(new_time, last_time),
            prog.load_double_constant(0.0)
        )

        self.nsvm_function(prog, instance, time_diff, new_time)

        instance.states[self.time_state_indices["last_time"]].set_nsvm_bundle(prog, values.Float.wbundle(new_time))
        instance.states[self.time_state_indices["last_time_valid"]].set_nsvm_bundle(
            prog, values.Boolean.wbundle(prog.load_int_constant(True))
        )
