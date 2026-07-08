from common import util
from engine import values
import ctypes

from engine.graph_instance import GraphInstance

from engine.nsvm_backend import nsvm
from engine.nsvm_backend.program import Program
from engine.nsvm_backend.buffer_allocator import StorageAllocator, FeedbackAllocator

from common import model
from common.model import ActivationOperator
from engine.variable import Variable
from engine import graph

from engine.replayed_object import replayedmethod


class Step(model.Step, graph.Graph):
    def __init__(self, name=""):
        super().__init__(name)

        self.graph_instance = GraphInstance(self)

        self.assembled_nsvm_program = None
        self.storage_buffers = None
        self.feedback_buffers = None
        self.constant_buffers = None
        self.feedback_int_buffer_size = 0
        self.feedback_double_buffer_size = 0

        # can either be "python" or "nsvm"
        self.storage_location = "python"

        self.compilation_feedback_valid = False
        self.cached_compilation_error_feedback = None

    @replayedmethod
    def set_name(self, name: str):
        return super().set_name(name)

    @replayedmethod
    def set_enabled(self, enabled: bool):
        if super().set_enabled(enabled):
            self.pipeline.invalidate_nsvm_step_information()
            return True
        return False

    @replayedmethod(reference_parameters={"variable"})
    def set_activation_variable(self, variable: Variable | None):
        if super().set_activation_variable(variable):
            if self.pipeline is not None:
                self.pipeline.invalidate_nsvm_step_information()
            return True
        return False

    @replayedmethod
    def set_activation_operator(self, activation_operator: ActivationOperator):
        if super().set_activation_operator(activation_operator):
            if self.pipeline is not None:
                self.pipeline.invalidate_nsvm_step_information()
            return True
        return False

    @replayedmethod
    def set_comparison_value(self, value: float | int):
        if super().set_comparison_value(value):
            if self.pipeline is not None:
                self.pipeline.invalidate_nsvm_step_information()
            return True
        return False

    def is_active(self):
        if not self.enabled:
            return False

        if self.activation_variable.value is None:
            return True
        
        variable = self.activation_variable.value

        if variable.length != 1:
            print(util.print_bold_red("Activation variable does not have length 1.\nIgnoring condition..."))
            return True

        if variable.datatype not in [values.Boolean, values.Integer, values.Float]:
            print(util.print_bold_red("Activation variable is not of datatype Boolean, Integer or Float.\nIgnoring condition..."))
            return True

        if variable.datatype == values.Boolean:
            if self.activation_operator == ActivationOperator.IS_TRUE:
                return variable.values[0].value
            elif self.activation_operator == ActivationOperator.IS_FALSE:
                return not variable.values[0].value
            else:
                print(util.print_bold_red("Encountered unknown activation condition. This is a BUG.\nIgnoring condition..."))
                return True
        else:
            if self.activation_operator == ActivationOperator.EQUAL:
                return variable.values[0].value == self.comparison_value
            elif self.activation_operator == ActivationOperator.NOT_EQUAL:
                return variable.values[0].value != self.comparison_value
            elif self.activation_operator == ActivationOperator.LESS:
                return variable.values[0].value < self.comparison_value
            elif self.activation_operator == ActivationOperator.GREATER:
                return variable.values[0].value > self.comparison_value
            elif self.activation_operator == ActivationOperator.LESS_EQUAL:
                return variable.values[0].value <= self.comparison_value
            elif self.activation_operator == ActivationOperator.GREATER_EQUAL:
                return variable.values[0].value >= self.comparison_value
            else:
                print(util.print_bold_red("Encountered unknown activation condition. This is a BUG.\nIgnoring condition..."))
                return True

    def execute(self, context):
        self.graph_instance.execute(context)

    def execute_nsvm(self, active_buffers):
        active_buffers.storage_buffers = ctypes.pointer(self.storage_buffers)
        active_buffers.feedback_buffers = ctypes.pointer(self.feedback_buffers)
        active_buffers.constant_buffers = ctypes.pointer(self.constant_buffers)
        nsvm.execute_program(self.assembled_nsvm_program, active_buffers)

    def nsvm_fill_step_information_always_active(self, step_information):
        step_information.activation_variable_index = 0
        step_information.activation_variable_offset = 0
        step_information.comparison_value_int = 0
        step_information.activation_mode = nsvm.ActivationMode.ALWAYS | nsvm.ActivationMode.INT

    def nsvm_fill_step_information(self, step_information):
        step_information.program = self.assembled_nsvm_program.operation_structs
        step_information.program_length = len(self.assembled_nsvm_program.operation_structs)
        step_information.constant_buffers = ctypes.pointer(self.constant_buffers)
        step_information.storage_buffers = ctypes.pointer(self.storage_buffers)
        step_information.feedback_buffers = ctypes.pointer(self.feedback_buffers)

        if self.enabled:
            if self.activation_variable.value is None:
                self.nsvm_fill_step_information_always_active(step_information)
            else:
                variable = self.activation_variable.value

                if variable.length != 1:
                    print(util.print_bold_red("Activation variable does not have length 1.\nIgnoring condition..."))
                    self.nsvm_fill_step_information_always_active(step_information)
                    return

                if variable.datatype not in [values.Boolean, values.Integer, values.Float]:
                    print(util.print_bold_red("Activation variable is not of datatype Boolean, Integer or Float.\nIgnoring condition..."))
                    self.nsvm_fill_step_information_always_active(step_information)
                    return

                step_information.activation_variable_index = variable.abstract_vbundle.values[0].allocation_number
                step_information.activation_variable_offset = 0

                if variable.datatype == values.Boolean:
                    step_information.comparison_value_int = 0
                    if self.activation_operator == ActivationOperator.IS_TRUE:
                        step_information.activation_mode = nsvm.ActivationMode.GREATER | nsvm.ActivationMode.INT
                    elif self.activation_operator == ActivationOperator.IS_FALSE:
                        step_information.activation_mode = nsvm.ActivationMode.EQUAL | nsvm.ActivationMode.INT
                    else:
                        print(util.print_bold_red("Encountered unknown activation condition. This is a BUG.\nIgnoring condition..."))
                        self.nsvm_fill_step_information_always_active(step_information)
                else:
                    comparison_value = 0
                    if self.comparison_value is not None:
                        comparison_value = self.comparison_value
                    if variable.datatype == values.Integer:
                        step_information.comparison_value_int = int(comparison_value)
                        step_information.activation_mode = nsvm.ActivationMode.INT
                    else:
                        step_information.comparison_value_double = comparison_value
                        step_information.activation_mode = nsvm.ActivationMode.DOUBLE

                    if self.activation_operator == ActivationOperator.EQUAL:
                        step_information.activation_mode |= nsvm.ActivationMode.EQUAL
                    elif self.activation_operator == ActivationOperator.NOT_EQUAL:
                        step_information.activation_mode |= nsvm.ActivationMode.NOT_EQUAL
                    elif self.activation_operator == ActivationOperator.LESS:
                        step_information.activation_mode |= nsvm.ActivationMode.LESS
                    elif self.activation_operator == ActivationOperator.GREATER:
                        step_information.activation_mode |= nsvm.ActivationMode.GREATER
                    elif self.activation_operator == ActivationOperator.LESS_EQUAL:
                        step_information.activation_mode |= nsvm.ActivationMode.LESS_EQUAL
                    elif self.activation_operator == ActivationOperator.GREATER_EQUAL:
                        step_information.activation_mode |= nsvm.ActivationMode.GREATER_EQUAL
                    else:
                        print(util.print_bold_red("Encountered unknown activation condition. This is a BUG.\nIgnoring condition..."))
                        self.nsvm_fill_step_information_always_active(step_information)
        else:
            step_information.activation_variable_index = 0
            step_information.activation_variable_offset = 0
            step_information.comparison_value_int = 0
            step_information.activation_mode = nsvm.ActivationMode.NEVER | nsvm.ActivationMode.INT

    def compile_if_needed(self, context):
        if self.graph_instance.function_valid:
            return False

        success = self.compile(context)
        self.set_error_condition(not success)
        return True


    def compile(self, context):
        self.invalidate_compilation_feedback()
        if self.storage_location == "nsvm":
            self.load_states_from_nsvm()
        return self.graph_instance.compile(context)

    def invalidate_compiled_function(self):
        self.graph_instance.invalidate_function()


    def compile_if_needed_nsvm(self, context):
        if self.compile_if_needed(context):
            self._compile_nsvm(context.main_loop)

    def _compile_nsvm(self, main_loop):
        """
            requires compile to be called first
        """
        #print("compiling for nsvm")
        #print("#"*100)
        prog = Program()
        prog.set_hidden_time_variable(main_loop.hidden_time_variable)
        prog.set_hidden_ticknumber_variable(main_loop.hidden_ticknumber_variable)
        prog.set_hidden_event_indicator_variable(main_loop.hidden_event_indicator_variable)
        prog.set_hidden_global_reset_event_variable(main_loop.hidden_global_reset_event_variable)
        prog.derive_vbundles([
            main_loop.hidden_time_variable,
            main_loop.hidden_ticknumber_variable,
            main_loop.hidden_event_indicator_variable,
            main_loop.hidden_global_reset_event_variable
        ] + self.pipeline.variables)


        states = set()
        self.graph_instance.collect_states(states)
        storage_alloc = StorageAllocator(states)
        self.storage_buffers = storage_alloc.allocate()
        prog.derive_sbundles(states)
        self.states = states

        feedbacks = set()
        self.graph_instance.collect_feedbacks(feedbacks)
        feedback_alloc = FeedbackAllocator(feedbacks)
        self.feedback_buffers = feedback_alloc.allocate()
        self.feedback_int_buffer_size = feedback_alloc.int_buffer_size
        self.feedback_double_buffer_size = feedback_alloc.double_buffer_size
        prog.derive_fbundles(feedbacks)
        self.feedbacks = feedbacks

        self.graph_instance.collect_operations(prog)

        #print(prog)
        prog.remove_hazards()
        #print("-"*100)

        prog.insert_extents()

        prog.allocate_working_values()
        self.int_working_buffer_length = prog.int_working_buffer_length
        self.double_working_buffer_length = prog.double_working_buffer_length

        self.constant_buffers = prog.allocate_constant_values()

        self.assembled_nsvm_program = prog.assemble()

        self.store_states_to_nsvm()

        #print("compilation successful")
        #print(prog)
        #print("#"*100)

        self.pipeline.invalidate_nsvm_step_information()

    def load_feedbacks_from_nsvm(self):
        for feedback in self.feedbacks:
            feedback.load_from_nsvm(self.feedback_buffers)

    def load_states_from_nsvm(self):
        for state in self.states:
            state.load_from_nsvm(self.storage_buffers)
        self.storage_location = "python"

    def store_states_to_nsvm(self):
        for state in self.states:
            state.store_to_nsvm(self.storage_buffers)
        self.storage_location = "nsvm"

    def reset_cached_compilation_feedback(self):
        self.graph_instance.reset_cached_compilation_feedback()
        self.cached_compilation_error_feedback = None

    def invalidate_compilation_feedback(self):
        self.compilation_feedback_valid = False
        self.pipeline.invalidate_compilation_feedback()

    def collect_compilation_feedback(self):
        if self.compilation_feedback_valid:
            return None
        self.compilation_feedback_valid = True
        graph_compilation_feedback = super().collect_compilation_feedback()
        cf = self.graph_instance.collect_compilation_feedback(self.feedback_buffers)

        error_feedback = (self.error_condition, )
        if error_feedback == self.cached_compilation_error_feedback:
            errors_unchanged = True
        else:
            errors_unchanged = False
            self.cached_compilation_error_feedback = error_feedback

        if graph_compilation_feedback is None and cf is None and errors_unchanged:
            return None
        if graph_compilation_feedback is None:
            graph_compilation_feedback = ([], )
        if cf is None:
            cf = ([], [])
        return (self.permanent_step_id, *error_feedback, *graph_compilation_feedback, *cf)

    def collect_feedback_buffer(self):
        return (
            self.permanent_step_id,
            self.feedback_buffers.int_buffer[0:self.feedback_int_buffer_size],
            self.feedback_buffers.double_buffer[0:self.feedback_double_buffer_size]
        )