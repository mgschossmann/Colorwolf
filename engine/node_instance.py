from common import util

from engine.node_element_instances import NodeInputInstance, NodeOutputInstance, NodeStateInstance, NodeFeedbackInstance

class NodeInstance():
    def __init__(self, graph_instance, node, *, initialize=True):
        self.graph_instance = graph_instance
        self.node = node

        self.deduction_error_state = False
        self.variable_conflict_state = False

        if initialize:
            self.inputs = [NodeInputInstance(graph_instance, i, node) for i in node.inputs]
            self.outputs = [NodeOutputInstance(graph_instance, o, node) for o in node.outputs]
            self.states = [NodeStateInstance(graph_instance, s, node) for s in node.states]
            self.feedbacks = [NodeFeedbackInstance(graph_instance, f, node) for f in node.feedbacks]
            self.derive_functions()

            self.node.init_instance(self)

        self.node.instances.update({self.graph_instance: self})
        self.cached_compilation_error_feedback = None

    def clone(self, node=None):
        if node is None:
            node = self.node
        
        new_instance = NodeInstance(self.graph_instance, node, initialize=False)

        new_instance.inputs = [ii.clone(ni, new_instance) for (ni, ii) in zip(node.inputs, self.inputs)]
        new_instance.outputs = [oi.clone(no, new_instance) for (no, oi) in zip(node.outputs, self.outputs)]
        new_instance.states = [si.clone(ns, new_instance) for (ns, si) in zip(node.states, self.states)]
        new_instance.feedbacks = [fi.clone(nf, new_instance) for (nf, fi) in zip(node.feedbacks, self.feedbacks)]
        new_instance.derive_functions()

        new_instance.node.init_instance(new_instance)

    def derive_functions(self):
        self.functions = [fu.create_instance(self.graph_instance, self) for fu in self.node.functions]

    def exception_wrapper(self, context, function):
        try:
            function(self, context)
            if self.node.error_state:
                self.node.error_state = False
        except KeyboardInterrupt:
            raise
        except BaseException:
            # In older versions of this program, ill-typed / cyclic graphs (usually)
            # led to python exceptions somewhere in the program
            # (e.g. an Integer operation tries to access member 'value' of an RGBColor value)
            # The following code was responsible for visually reporting error conditions to users.
            # With the introduction of topological ordering and explicit type deduction, there are
            # explicit checks for ill-typed and cyclic graphs. Exceptions thrown during compilation
            # (unless KeyboardInterrupt) are considered bugs.
            # This code however still highlights affected nodes to aid in debugging. 
            if not self.node.error_state:
                self.node.error_state = True
                util.print_error_message("Exception in Node \"" + self.node.title.value + "\":")
            raise # we have to raise the exception so that the main loop does not attempt graph execution

    def get_input(self, input_index, fn_context):
        index = fn_context.input_index_mapping[input_index]
        return self.inputs[input_index].get_value(index)

    def set_output(self, output_index, fn_context, value):
        index = fn_context.output_index_mapping[output_index]
        self.outputs[output_index].set_value(index, value)

    def set_state(self, state_index, fn_context, value):
        index = fn_context.state_index_mapping[state_index]
        self.states[state_index].set_value(index, value)

    def set_feedback(self, feedback_index, fn_context, value):
        index = fn_context.feedback_index_mapping[feedback_index]
        self.feedbacks[feedback_index].set_value(index, value)

    def get_state(self, state_index, fn_context):
        index = fn_context.state_index_mapping[state_index]
        return self.states[state_index].get_value(index)

    def load_states_from_nsvm(self):
        for state in self.states:
            state.load_from_nsvm()

    def store_states_to_nsvm(self):
        for state in self.states:
            state.store_to_nsvm()

    def load_feedbacks_from_nsvm(self):
        for feedback in self.feedbacks:
            feedback.load_from_nsvm()

    def store_feedbacks_to_nsvm(self):
        for feedback in self.feedbacks:
            feedback.store_to_nsvm()

    def set_deduction_error_state(self, deduction_error_state):
        if deduction_error_state:
            if not self.deduction_error_state:
                self.deduction_error_state = True
                self.node.register_failed_deduction(self)
        else:
            if self.deduction_error_state:
                self.deduction_error_state = False
                self.node.deregister_failed_deduction(self)

    def set_variable_conflict_state(self, variable_conflict_state):
        if variable_conflict_state:
            if not self.variable_conflict_state:
                self.variable_conflict_state = True
                self.node.register_variable_conflict(self)
        else:
            if self.variable_conflict_state:
                self.variable_conflict_state = False
                self.node.deregister_variable_conflict(self)

    def reset_cached_compilation_feedback(self):
        for input in self.inputs:
            input.reset_cached_compilation_feedback()
        for output in self.outputs:
            output.reset_cached_compilation_feedback()
        for feedback in self.feedbacks:
            feedback.reset_cached_compilation_feedback()
        self.cached_compilation_error_feedback = None

    def collect_compilation_feedback(self, feedback_buffers):
        input_compilation_feeback = [cf for cf in (input.collect_compilation_feedback() for input in self.inputs) if cf is not None]
        output_compilation_feeback = [cf for cf in (output.collect_compilation_feedback() for output in self.outputs) if cf is not None]
        feedback_compilation_feeback = [cf for cf in (feedback.collect_compilation_feedback(feedback_buffers) for feedback in self.feedbacks) if cf is not None]

        error_feedback = (self.deduction_error_state, self.variable_conflict_state)
        if error_feedback == self.cached_compilation_error_feedback:
            errors_unchanged = True
        else:
            errors_unchanged = False
            self.cached_compilation_error_feedback = error_feedback

        if len(input_compilation_feeback) + len(output_compilation_feeback) + len(feedback_compilation_feeback) == 0 and errors_unchanged:
            return None
        return (self.node.permanent_node_id, input_compilation_feeback, output_compilation_feeback, feedback_compilation_feeback, *error_feedback)

    def collect_states(self, result):
        self.node.collect_states_for_instance(self, result)

    def collect_feedbacks(self, result):
        self.node.collect_feedbacks_for_instance(self, result)

    def notify_input_added(self, position):
        self.inputs.insert(position, NodeInputInstance(self.graph_instance, self.node.inputs[position], self.node))

    def notify_output_added(self, position):
        self.outputs.insert(position, NodeOutputInstance(self.graph_instance, self.node.outputs[position], self.node))

    def notify_state_added(self, position):
        self.states.insert(position, NodeStateInstance(self.graph_instance, self.node.states[position], self.node))

    def notify_feedback_added(self, position):
        self.feedbacks.insert(position, NodeFeedbackInstance(self.graph_instance, self.node.feedbacks[position], self.node))

    def notify_input_removed(self, position):
        self.inputs.pop(position)

    def notify_output_removed(self, position):
        self.outputs.pop(position)

    def notify_state_removed(self, position):
        self.states.pop(position)

    def notify_feedback_removed(self, position):
        self.feedbacks.pop(position)

    def notify_ports_reordered(self, direction, indices):
        if direction == "inputs":
            ports = self.inputs
        elif direction == "outputs":
            ports = self.outputs
        else:
            raise ValueError("direction must be either 'inputs' or 'outputs'")

        ports[:] = [ports[i] for i in indices]

    def deregister(self):
        for input in self.inputs:
            input.deregister()
        
        for output in self.outputs:
            output.deregister()

        for state in self.states:
            state.deregister()

        for feedback in self.feedbacks:
            feedback.deregister()

        for function in self.functions:
            function.deregister()

        self.set_deduction_error_state(False)
        self.set_variable_conflict_state(False)
        self.node.instances.pop(self.graph_instance)