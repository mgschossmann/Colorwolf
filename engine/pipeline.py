import weakref
import ctypes

from engine import values
from common import model

from engine.pipeline_step import Step
from engine.group import Group
from engine.variable import Variable

from engine.nsvm_backend.buffer_allocator import VariableAllocator
from engine.nsvm_backend import nsvm

from engine.replayed_object import ReplayedObject, replayedmethod

class Pipeline(model.Pipeline, ReplayedObject):
    step_type = Step
    group_type = Group
    variable_type = Variable

    def __init__(self, initial_steps=[]):
        super().__init__(initial_steps)

        self.variable_allocation_valid = False
        self.variable_allocator = None
        self.variable_buffers = None
        self.last_variable_buffers = None
        self.next_variable_buffers = None
        self.initial_value_buffers = None
        self.working_buffers = None
        self.last_main_loop = lambda : None
        self.nsvm_step_information_valid = False

        self.compilation_feedback_valid = False

    def resolve_tree_path(self, tree_path):
        if len(tree_path) >= 2 and tree_path[0] == "step":
            index = int(tree_path[1])
            return self.steps[index].resolve_tree_path(tree_path[2:])
        if len(tree_path) >= 2 and tree_path[0] == "group":
            index = int(tree_path[1])
            return self.groups[index].resolve_tree_path(tree_path[2:])
        if len(tree_path) >= 2 and tree_path[0] == "variable":
            index = int(tree_path[1])
            return self.variables[index].resolve_tree_path(tree_path[2:])
        return super().resolve_tree_path(tree_path)

    def _update_variable_storage(self):
        for variable in self.variables:
            variable._update_storage_if_needed()

    class _compilation_context():
        def __init__(self, main_loop):
            self.main_loop = main_loop


    def compile_if_needed(self, main_loop):
        self._update_variable_storage()

        for step in self.steps:
            step.compile_if_needed(self._compilation_context(main_loop))

    def compile_if_needed_nsvm(self, main_loop):
        self._update_variable_storage()

        if self.last_main_loop() is not main_loop or not self.variable_allocation_valid:
            self.update_variable_allocation(main_loop)

        for step in self.steps:
            step.compile_if_needed_nsvm(self._compilation_context(main_loop))

        int_working_buffer_length = max([step.int_working_buffer_length for step in self.steps], default=0)
        double_working_buffer_length = max([step.double_working_buffer_length for step in self.steps], default=0)

        int_buffer = (ctypes.c_int64 * int_working_buffer_length)()
        double_buffer = (ctypes.c_double * double_working_buffer_length)()
        self.working_buffers = nsvm.StructDirectBuffers(int_buffer, double_buffer)

        self.last_main_loop = weakref.ref(main_loop)

    def execute(self, main_loop):
        for step in self.steps:
            if step.is_active():
                class execution_context():
                    def __init__(self, main_loop):
                        self.main_loop = main_loop
        
                step.execute(execution_context(main_loop))
                self._apply_variable_changes_for_executed_step(step)

    def execute_nsvm(self, main_loop):
        self.update_nsvm_initial_values()

        #for variable in self.variables:
        #    variable.store_to_nsvm(self.variable_buffers)

        # initialize variables
        self.variable_allocator.copy_buffers(self.variable_buffers, self.initial_value_buffers)

        main_loop.hidden_time_variable.store_to_nsvm(self.variable_buffers)
        main_loop.hidden_ticknumber_variable.store_to_nsvm(self.variable_buffers)
        main_loop.hidden_event_indicator_variable.store_to_nsvm(self.variable_buffers)
        main_loop.hidden_global_reset_event_variable.store_to_nsvm(self.variable_buffers)

        if not self.nsvm_step_information_valid:
            self.step_information_array = (nsvm.StructStepInformation*len(self.steps))()
            for step, step_information in zip(self.steps, self.step_information_array):
                step.nsvm_fill_step_information(step_information)
            self.nsvm_step_information_valid = True

        pipeline_information = nsvm.StructPipelineInformation(
            self.step_information_array,
            len(self.step_information_array),
            ctypes.pointer(self.working_buffers),
            ctypes.pointer(self.variable_buffers)
        )

        nsvm.execute_pipeline(pipeline_information)

        for variable in self.variables:
            if variable.output_path.startswith("/"):
                variable.load_from_nsvm(self.variable_buffers)

    def invalidate_nsvm_step_information(self):
        self.nsvm_step_information_valid = False

    def update_nsvm_initial_values(self, update_all=False):
        for variable in self.variables:
            if update_all or variable.initial_values_changed:
                variable.store_to_nsvm(self.initial_value_buffers)
                variable.initial_values_changed = False

    def swap_variable_buffers(self):
        self.next_variable_buffers, self.variable_buffers = self.variable_buffers, self.next_variable_buffers
        
    def invalidate_compiled_functions(self):
        for step in self.steps:
            step.invalidate_compiled_function()

    def invalidate_variable_allocation(self, reset=False):
        self.variable_allocation_valid = False
        if reset:
            self.variable_allocator = None

    def invalidate_all_compilation_results(self):
        for group in self.groups:
            group.invalidate_topological_sorting()
        for step in self.steps:
            step.invalidate_topological_sorting()
        self.invalidate_nsvm_step_information()
        self.invalidate_variable_allocation()

    def update_variable_allocation(self, main_loop):
        if self.variable_allocator is None or self.last_main_loop() is not main_loop:
            self.variable_allocator = VariableAllocator([
                main_loop.hidden_time_variable,
                main_loop.hidden_ticknumber_variable,
                main_loop.hidden_event_indicator_variable,
                main_loop.hidden_global_reset_event_variable
            ] + self.variables)

        variable_buffers = self.variable_allocator.allocate(num_buffers=3)
        self.variable_buffers, self.next_variable_buffers, self.initial_value_buffers = variable_buffers
        self.last_variable_buffers = None
        self.variable_allocation_valid = True

        self.update_nsvm_initial_values(update_all=True)

    def reset_event_counters(self):
        for variable in self.variables:
            variable.reset_event_counter()

    def reset_variables(self):
        for variable in self.variables:
            variable.values = variable.initial_values[:]#[value.clone() for value in variable.initial_values]
            variable.next_values = variable.initial_values[:]#[value.clone() for value in variable.values]

    def detect_output_changes(self, set_all_changed=False):
        for variable in self.variables:
            equal = len(variable.values) == len(variable.last_final_values)
            if equal:
                for i in range(len(variable.values)):
                    if not variable.values[i].equals(variable.last_final_values[i]):
                        equal = False
                        break

            variable.output_changed = set_all_changed or not equal
            variable.last_final_values = [value.clone() for value in variable.values]

    def detect_output_changes_nsvm(self, set_all_changed=False):
        for variable in self.variables:
            output_changed = True
            if variable.output_path != "":
                if variable.last_datatype_id == variable.datatype_id:
                    if variable.last_length == variable.length:
                        if self.last_variable_buffers is not None:
                            output_changed = False
                            for value, last_value in zip(variable.abstract_vbundle.values, variable.last_abstract_vbundle.values):
                                first = self.variable_buffers
                                second = self.last_variable_buffers
                                first_idx = value.allocation_number
                                second_idx = last_value.allocation_number
                                datatype = value.nsvm_datatype
                                length = value.length
                                if not nsvm.compare_arrays(datatype, first, second, first_idx, second_idx, length):
                                    output_changed = True
                                    break

            variable.output_changed = set_all_changed or output_changed
            variable.last_datatype_id = variable.datatype_id
            variable.last_length = variable.length
            variable.last_abstract_vbundle = variable.abstract_vbundle

        self.last_variable_buffers = self.variable_buffers


    def _apply_variable_changes(self):
        for variable in self.variables:
            variable.values = variable.next_values
            variable.next_values = [value.clone() for value in variable.values]

    def _apply_variable_changes_for_executed_step(self, step):
        for variable, _ in step.graph_instance.modified_variables:
            variable.values = variable.next_values
            variable.next_values = variable.next_values[:]#[value.clone() for value in variable.values]

    def add_existing_step(self, step, position=None):
        super().add_existing_step(step, position)
        self.invalidate_nsvm_step_information()

    @replayedmethod
    def add_new_step(self, name: str, position: int | None = None):
        return super().add_new_step(name, position=position)

    @replayedmethod
    def duplicate_step(self, src_position: int, dst_position: int | None = None):
        return super().duplicate_step(src_position, dst_position=dst_position)

    @replayedmethod
    def remove_step(self, position: int):
        super().remove_step(position)
        self.invalidate_nsvm_step_information()

    @replayedmethod
    def swap_steps(self, position1: int, position2: int):
        super().swap_steps(position1, position2)
        self.invalidate_nsvm_step_information()

    @replayedmethod
    def move_step(self, src_position: int, dest_position: int):
        super().move_step(src_position, dest_position)
        self.invalidate_nsvm_step_information()

    @replayedmethod
    def add_new_group(self, name: str, position: int | None = None):
        return super().add_new_group(name, position=position)

    @replayedmethod
    def duplicate_group(self, src_position: int, dst_position: int | None = None):
        return super().duplicate_group(src_position, dst_position=dst_position)

    @replayedmethod
    def remove_group(self, position: int):
        return super().remove_group(position)

    @replayedmethod
    def swap_groups(self, position1: int, position2: int):
        return super().swap_groups(position1, position2)

    @replayedmethod
    def move_group(self, src_position: int, dest_position: int):
        return super().move_group(src_position, dest_position)

    @replayedmethod
    def import_groups_from_pipeline(self, source: model.Pipeline):
        return super().import_groups_from_pipeline(source)

    @replayedmethod
    def add_variable(self, name: str, datatype_id: model.values.DatatypeId):
        var = super().add_variable(name, datatype_id)

        if self.variable_allocator is not None:
            self.variable_allocator.add_variable(var)
        self.invalidate_variable_allocation()

        return var

    @replayedmethod(reference_parameters={"var"})
    def remove_variable(self, var: Variable):
        super().remove_variable(var)

        if self.variable_allocator is not None:
            self.variable_allocator.remove_variable(var)

        self.invalidate_compiled_functions()
        self.invalidate_variable_allocation()

    def dispatch_vumeter_values(self, vumeter_path, vumeter_values):
        for variable in self.variables:
            if variable.input_path == vumeter_path:
                if variable.datatype == values.Float:
                    if len(vumeter_values) == variable.length:
                        initial_values = vumeter_values[:]
                    elif len(vumeter_values) > variable.length:
                        initial_values = vumeter_values[:variable.length]
                    else:
                        initial_values = [0.0]*variable.length
                        initial_values[:len(vumeter_values)] = vumeter_values
                    variable.initial_values = [variable.datatype(value) for value in initial_values]
                    variable.initial_values_changed = True

    def dispatch_osc_messages_simple(self, osc_messages):
        for message in osc_messages:
            for variable in self.variables:
                if variable.input_path.endswith("*"):
                    prefix = variable.input_path[:-1]
                    if variable.input_path != "":
                        if message.address_pattern.startswith(prefix):
                            path_suffix = message.address_pattern[len(prefix):]
                            try:
                                index = int(path_suffix)
                            except ValueError:
                                continue
                            variable.dispatch_osc_message_to_element(message, index)
                else:
                    if variable.input_path != "":
                        if variable.input_path == message.address_pattern:
                            variable.dispatch_osc_message(message)

    def dispatch_evdev_inputs(self, devices):
        if len(devices) == 0:
            return

        # collect key and axis states:
        states = {}
        for device in devices:
            device.dispatch_key_states(states)
        for device in devices:
            device.dispatch_axis_positions(states)

        # collect and sum up all events
        eventctrs = {}
        for device in devices:
            device.dispatch_counters(eventctrs)

        # dispatch key states
        for variable in self.variables:
            if issubclass(variable.datatype, values.NumberDatatype):
                if variable.input_path != "":
                    if variable.input_path in states.keys():
                        new_values = [states[variable.input_path]] * variable.length
                        variable.initial_values = [variable.datatype(value) for value in new_values]
                        variable.initial_values_changed = True


        # dispatch events
        for variable in self.variables:
            if variable.datatype == values.Event:
                if variable.input_path != "":
                    if variable.input_path in eventctrs.keys():
                        for initial_value in variable.initial_values:
                            initial_value.increment_counter(eventctrs[variable.input_path])
                        variable.initial_values_changed = True


    def dispatch_artnet_input(self, path_prefix, artnet_input, to_nsvm=False):
        for variable in self.variables:
            if variable.datatype == values.Integer or variable.datatype == values.Float:
                if variable.input_path != "" and variable.input_path.startswith(path_prefix + "/"):
                    try:
                        universe_nr = int(variable.input_path[len(path_prefix + "/"):])
                    except ValueError:
                        continue

                    if universe_nr in artnet_input.universes:
                        if variable.length == 512:
                            if to_nsvm:
                                variable.abstract_vbundle.values[0].store_bytes_to_buffer(self.initial_value_buffers, artnet_input.universes[universe_nr])
                            else:
                                variable.initial_values = [variable.datatype(v) for v in artnet_input.universes[universe_nr]]

    def generate_osc_output_messages(self):
        messages = []
        for variable in self.variables:
            if variable.output_changed:
                if variable.output_path.startswith("/"):
                    if variable.output_path.endswith("*"):
                        for index in range(variable.length):
                            messages.append(variable.values[index].generate_osc_message(variable.output_path[:-1] + str(index)))
                    else:
                        if variable.length == 1:
                            messages.append(variable.values[0].generate_osc_message(variable.output_path))
                        else:
                            messages.append(variable.datatype.generate_osc_message_from_array(variable.values, variable.output_path))

        return messages

    def generate_dmx_output_values(self, dmx_path, from_nsvm=False):
        for variable in self.variables:
            if variable.output_path == dmx_path:
                if issubclass(variable.datatype, values.NumberDatatype):
                    if from_nsvm:
                        return variable.abstract_vbundle.values[0].load_bytes_from_buffer(self.variable_buffers, maxlen=512)
                    else:
                        new_values = [0]*512
                        for index in range(min(variable.length, 512)):
                            new_values[index] = variable.values[index].value
                        return bytes([min(255, max(0, int(value))) for value in new_values])
        return None

    def reset_cached_compilation_feedback(self):
        for step in self.steps:
            step.reset_cached_compilation_feedback()

    def invalidate_compilation_feedback(self):
        self.compilation_feedback_valid = False

    def invalidate_all_compilation_feedback(self):
        for step in self.steps:
            step.invalidate_compilation_feedback()

    def collect_compilation_feedback(self):
        if self.compilation_feedback_valid:
            return None
        self.compilation_feedback_valid = True
        step_compilation_feedback = [cf for cf in (step.collect_compilation_feedback() for step in self.steps) if cf is not None]
        group_compilation_feedback = [cf for cf in (group.collect_compilation_feedback() for group in self.groups) if cf is not None]
        if len(step_compilation_feedback) + len(group_compilation_feedback) == 0:
            return None
        return (self.permanent_pipeline_id, step_compilation_feedback, group_compilation_feedback)

    def collect_feedback_buffers(self):
        return [step.collect_feedback_buffer() for step in self.steps]