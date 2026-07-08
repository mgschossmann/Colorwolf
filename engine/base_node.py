from common import mutable
from common import model

from engine.node_elements import NodeInput
from engine.node_elements import NodeOutput
from engine.node_elements import NodeState
from engine.node_elements import NodeFeedback
from engine import values

from engine.node_functions import DefaultNodeFunction

from engine.replayed_object import ReplayedObject, replayedmethod

class BaseNode(model.BaseNode, ReplayedObject):
    node_input_class = NodeInput
    node_output_class = NodeOutput
    node_state_class = NodeState
    node_feedback_class = NodeFeedback
    all_datatypes_by_id = values.all_datatypes_by_id

    def __init__(self, x, y):
        super().__init__(x, y, initialize=False)
        self.functions = []

        self.instances = {}
        self.initialize()
        self.generate_and_link_functions()

        self.error_state = False
        self.deduction_error_state = False
        self.variable_conflict_state = False
        self.deduction_failures = set()
        self.variable_conflicts = set()

    def resolve_tree_path(self, tree_path):
        if len(tree_path) >= 2 and tree_path[0] == "input":
            index = int(tree_path[1])
            return self.inputs[index].resolve_tree_path(tree_path[2:])
        if len(tree_path) >= 2 and tree_path[0] == "output":
            index = int(tree_path[1])
            return self.outputs[index].resolve_tree_path(tree_path[2:])
        return super().resolve_tree_path(tree_path)

    @replayedmethod
    def set_position(self, position: mutable.Position):
        return super().set_position(position)

    def init_instance(self, instance):
        instance._execute_in_const_function = False

        instance.input_index_mappings = []
        instance.output_index_mappings = []
        instance.state_index_mappings = []
        instance.feedback_index_mappings = []

    def generate_functions(self):
        function = DefaultNodeFunction(self)
        self.functions = [function]
        function.sources = self.inputs[:]
        function.sinks = self.outputs[:]

    def link_functions(self):
        for input in self.inputs:
            input.function_sinks = []
        for output in self.outputs:
            output.function_source = None

        for function in self.functions:
            for source in function.sources:
                if isinstance(source, NodeInput):
                    source.function_sinks.append(function)
            for sink in function.sinks:
                if isinstance(sink, NodeOutput):
                    assert sink.function_source is None
                    sink.function_source = function

        for output in self.outputs:
            assert output.function_source is not None

    def generate_and_link_functions(self):
        self.generate_functions()
        self.link_functions()
        if self.graph is not None:
            self.graph.invalidate_topological_sorting()

        for instance in self.instances.values():
            instance.derive_functions()

    def add_input(self, title, type_id, *args, position=None):
        super().add_input(title, type_id, *args, position=position)
        if position is None:
            position = len(self.inputs) - 1
        for instance in self.instances.values():
            instance.notify_input_added(position)

    def add_const_input(self, title, type_id, *args, position=None):
        super().add_const_input(title, type_id, *args, position=position)
        if position is None:
            position = len(self.inputs) - 1
        for instance in self.instances.values():
            instance.notify_input_added(position)

    def remove_input(self, position):
        super().remove_input(position)
        for instance in self.instances.values():
            instance.notify_input_removed(position)
    
    def add_output(self, title, type_id, *args, position=None):
        super().add_output(title, type_id, *args, position=position)
        if position is None:
            position = len(self.outputs) - 1
        for instance in self.instances.values():
            instance.notify_output_added(position)

    def remove_output(self, position):
        super().remove_output(position)
        for instance in self.instances.values():
            instance.notify_output_removed(position)
    
    def add_state(self, title, type_id, *args, position=None, force_single=False):
        super().add_state(title, type_id, *args, position=position, force_single=force_single)
        if position is None:
            position = len(self.states) - 1
        for instance in self.instances.values():
            instance.notify_state_added(position)

    def remove_state(self, position):
        super().remove_state(position)
        for instance in self.instances.values():
            instance.notify_state_removed(position)
    
    def add_feedback(self, title, type_id, *args, position=None):
        super().add_feedback(title, type_id, *args, position=position)
        if position is None:
            position = len(self.feedbacks) - 1
        for instance in self.instances.values():
            instance.notify_feedback_added(position)

    def remove_feedback(self, position):
        super().remove_feedback(position)
        for instance in self.instances.values():
            instance.notify_feedback_removed(position)

    def reorder_ports(self, direction, indices):
        super().reorder_ports(direction, indices)
        for instance in self.instances.values():
            instance.notify_ports_reordered(direction, indices)

    def clone(self):
        new_node = super().clone()
        new_node.generate_and_link_functions()   # regenerate functions, because the inputs were changed
        return new_node

    def deregister(self):
        super().deregister()
        for instance in list(self.instances.values()):
            instance.deregister()

    def _update_deduction_error_state(self):
        self.deduction_failures = {
            instance for instance in self.deduction_failures
            if instance in self.instances.values() and instance.deduction_error_state
        }
        self.deduction_error_state = len(self.deduction_failures) > 0

    def deregister_failed_deduction(self, instance):
        self.deduction_failures.remove(instance)
        self._update_deduction_error_state()

    def register_failed_deduction(self, instance):
        self.deduction_failures.add(instance)
        self._update_deduction_error_state()

    def _update_variable_conflict_state(self):
        self.variable_conflicts = {
            instance for instance in self.variable_conflicts
            if instance in self.instances.values() and instance.variable_conflict_state
        }
        self.variable_conflict_state = len(self.variable_conflicts) > 0

    def deregister_variable_conflict(self, instance):
        self.variable_conflicts.remove(instance)
        self._update_variable_conflict_state()

    def register_variable_conflict(self, instance):
        self.variable_conflicts.add(instance)
        self._update_variable_conflict_state()

    class _function_context:
        def __init__(self, context):
            self.context = context
            self.input_index_mapping = None
            self.output_index_mapping = None
            self.state_index_mapping = None
            self.feedback_index_mapping = None

    def function(self, instance, fn_context):
        pass

    def multi_instance_anyconst_function(self, instance, context):
        fn_context = self._function_context(context)
        for input_index_mapping, output_index_mapping, state_index_mapping, feedback_index_mapping in zip(instance.input_index_mappings, instance.output_index_mappings, instance.state_index_mappings, instance.feedback_index_mappings):
            fn_context.input_index_mapping = input_index_mapping
            fn_context.output_index_mapping = output_index_mapping
            fn_context.state_index_mapping = state_index_mapping
            fn_context.feedback_index_mapping = feedback_index_mapping
            self.function(instance, fn_context)

    def multi_instance_function(self, instance, context):
        if not instance._execute_in_const_function:
            self.multi_instance_anyconst_function(instance, context)

    def multi_instance_const_function(self, instance, context):
        if instance._execute_in_const_function:
            self.multi_instance_anyconst_function(instance, context)

    def multi_instance_preconst_function(self, instance, context):
        self.multi_instance_const_function(instance, context)


    # takes an array of input datatypes
    # returns an array of deducted output datatypes
    # returns None if the node cannot handle the given input datatypes
    # does not change state of the node
    # by default a node can only handle the datatypes specified in its __init__ method
    # this method can take const_input values into account
    def deduce_datatypes(self, instance, input_datatypes):
        if len(input_datatypes) != len(self.inputs):
            raise ValueError("deduce_datatypes expects len(self.inputs) input_datatypes")

        for input, input_datatype in zip(self.inputs, input_datatypes):
            if not input._datatype.can_cast_from(input_datatype):
                return None

        return [output.node_output._datatype for output in instance.outputs]

    def prededuce_datatypes(self, instance, input_datatypes):
        return self.deduce_datatypes(instance, input_datatypes)

    # takes an array of input datatypes
    # configures the node to deal with the given inputs, introduces casting if necessary
    # sets the output datatype
    # should only be called if deduce_datatypes succeded for the given arguments
    def set_datatypes(self, instance, input_datatypes, output_datatypes):
        for input, input_datatype in zip(instance.inputs, input_datatypes):
            input.set_cast_function(input.node_input._datatype, input_datatype)
        
        for dt, output in zip(output_datatypes, instance.outputs):
            if output._datatype is not dt:
                output.set_datatype(dt)

    def preset_datatypes(self, instance, input_datatypes, output_datatypes):
        self.set_datatypes(instance, input_datatypes, output_datatypes)

    def raw_preset_datatypes(self, instance, input_datatypes, output_datatypes):
        for output, datatype in zip(instance.outputs, output_datatypes):
            output.set_datatype(datatype)

    def _deduce_multiplicity(self, input_multiplicities):
        if len(input_multiplicities) != len(self.inputs):
            raise ValueError("deduce_multiplicities expects len(self.inputs) input_multiplicities")

        input_multiplicities_without_one = [x for x in input_multiplicities if x != 1]

        if len(input_multiplicities_without_one) == 0:
            return 1

        if min(input_multiplicities_without_one) != max(input_multiplicities_without_one):
            return None  # not allowed (at least not in the default case)
        
        return min(input_multiplicities_without_one)

    # takes an array of input multiplicities
    # returns an array of deducted output multiplicities
    # returns None if the node cannot handle the given input multiplicities
    # does not change state of the node
    # this method can take const_input values into account
    # by default nodes of multiplicity N can take inputs of multiplicity N and of multiplicity 1
    # that implies that there cannot be two inputs of different multiplicity unequal to 1
    def deduce_multiplicities(self, instance, input_multiplicities):
        multiplicity = self._deduce_multiplicity(input_multiplicities)
        if multiplicity is None:
            return None
        return [multiplicity for output in instance.outputs]

    def prededuce_multiplicities(self, instance, input_multiplicities):
        return self.deduce_multiplicities(instance, input_multiplicities)
        
    # takes an array of input multiplicities
    # configures the node to deal with the given multiplicities
    # sets the output multiplicities
    # creates the function instances
    # should only be called if deduce_multiplicities succeded for the given arguments
    def set_multiplicities(self, instance, input_multiplicities, output_multiplicities):
        multiplicity = self._deduce_multiplicity(input_multiplicities)
        instance.input_index_mappings = [[0 if x==1 else n for x in input_multiplicities] for n in range(multiplicity)]
        instance.output_index_mappings = [[n for _ in range(len(self.outputs))] for n in range(multiplicity)]
        instance.state_index_mappings = [[n if not state.force_single else 0 for state in self.states] for n in range(multiplicity)]
        instance.feedback_index_mappings = [[n for _ in range(len(self.feedbacks))] for n in range(multiplicity)]
        for output in instance.outputs:
            output.set_multiplicity(multiplicity)
        for state in instance.states:
            if state.node_state.force_single:
                state.set_multiplicity(1)
            else:
                state.set_multiplicity(multiplicity)
        for feedback in instance.feedbacks:
            feedback.set_multiplicity(multiplicity)

    def preset_multiplicities(self, instance, input_multiplicities, output_multiplicities):
        self.set_multiplicities(instance, input_multiplicities, output_multiplicities)

    def raw_preset_multiplicities(self, instance, input_multiplicities, output_multiplicities):
        for output, multiplicity in zip(instance.outputs, output_multiplicities):
            output.set_multiplicity(multiplicity)


    def _deduce_constness(self, input_constnesses):
        if len(input_constnesses) != len(self.inputs):
            raise ValueError("deduce_constnesses expects len(self.inputs) input_constnesses")

        for input_constness, input in zip(input_constnesses, self.inputs):
            if not input_constness:
                if input.requires_const:
                    return None
                return False
        return True

    # takes an array of input constnesses
    # returns an array of deducted output constnesses
    # returns None if the node cannot handle the given input constnesses
    # does not change state of the node
    # this method can take const_input values into account
    # by default nodes only have const outputs if all inputs are const 
    def deduce_constnesses(self, instance, input_constnesses):
        constness = self._deduce_constness(input_constnesses)
        if constness is None:
            return None
        return [constness]*len(instance.outputs)

    def prededuce_constnesses(self, instance, input_constnesses):
        return self.deduce_constnesses(instance, input_constnesses)
        
    # takes an array of input constnesses
    # configures the node to deal with the given constnesses
    # sets the output constnesses
    # creates the function instances
    # should only be called if deduce_constnesses succeded for the given arguments
    def set_constnesses(self, instance, input_constnesses, output_constnesses):
        instance._execute_in_const_function = all(input_constnesses + output_constnesses)
        for output, constness in zip(instance.outputs, output_constnesses):
            output.set_constness(constness)

    def preset_constnesses(self, instance, input_constnesses, output_constnesses):
        self.set_constnesses(instance, input_constnesses, output_constnesses)

    def raw_preset_constnesses(self, instance, input_constnesses, output_constnesses):
        for output, constness in zip(instance.outputs, output_constnesses):
            output.set_constness(constness)

    # homogenously typed nodes are nodes that
    #   - have only one output and
    #   - can deal with different datatypes
    #   - as long as all inputs can be cast into the same type which will be the output type
    #
    # supported types are given in preference order 
    @staticmethod
    def generate_deduce_datatypes_for_homogenously_typed_node(supported_types):
        def deduce_datatypes(self, instance, input_datatypes):
            if len(input_datatypes) != len(self.inputs):
                raise ValueError("deduce_datatypes expects len(input_datatypes) == len(self.inputs)")

            for output_datatype in supported_types:
                all_can_cast = True
                for input_datatype in input_datatypes:
                    if not output_datatype.can_cast_from(input_datatype):
                        all_can_cast = False
                if all_can_cast:
                    return [output_datatype]

            return None
        
        return deduce_datatypes

    def generate_set_datatypes_for_homogenously_typed_node():
        def set_datatypes(self, instance, input_datatypes, output_datatypes):
            output_datatype = output_datatypes[0]

            for input, input_datatype in zip(instance.inputs, input_datatypes):
                input.set_cast_function(output_datatype, input_datatype)

            instance.outputs[0].set_datatype(output_datatype)

        return set_datatypes

    def instance_provides_operations(self, prog, instance):
        return not instance._execute_in_const_function

    def collect_operations_for_instance(self, prog, instance):
        pass

    def collect_states_for_instance(self, instance, result):
        for state in instance.states:
            result.add(state)

    def collect_feedbacks_for_instance(self, instance, result):
        for feedback in instance.feedbacks:
            result.add(feedback)

    def get_modified_variables(self, instance, context):
        return []

    def collect_compilation_feedback(self):
        input_compilation_feeback = [cf for cf in (input.collect_compilation_feedback() for input in self.inputs) if cf is not None]
        if len(input_compilation_feeback) == 0:
            return None
        return (self.permanent_node_id, input_compilation_feeback, )