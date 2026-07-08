from engine import values

class NodeInputInstance():
    def __init__(self, graph_instance, node_input, node_instance):
        self.graph_instance = graph_instance
        self.node_input = node_input
        self.node_instance = node_instance
        self.source = None

        self.event_value = values.Event()
        self.event_buffer = values.Event()

        self.cast_function = None
        self.nsvm_cast_function = None

        self.node_input.instances.update({self.graph_instance: self})

        self.reset_cached_compilation_feedback()

    def clone(self, node_input=None, node_instance=None):
        if node_input is None:
            node_input = self.node_input
        if node_instance is None:
            node_instance = self.node_instance

        new_instance = NodeInputInstance(self.graph_instance, node_input, node_instance)

        return new_instance

    def set_static(self):
        self.source = None

    def increment_event_counter(self):
        main_loop = self.node_input.parent.graph.pipeline.model.main_loop
        if main_loop.backend == "nsvm":
            main_loop.trigger_event(self.get_id())
        else:
            self.event_buffer.increment_counter(1)

    def connect(self, source):
        self.source = source.instances[self.graph_instance]

    def get_effective_datatype(self):
        if self.node_input.recursive:
            return values.Empty
        if self.node_input.connected:
            if self.source is None:
                self.source = self.node_input.source.instances[self.graph_instance]
            return self.source._datatype
        else:
            return self.node_input._datatype

    def get_multiplicity(self):
        if self.node_input.recursive:
            return 1
        if self.node_input.connected:
            if self.source is None:
                self.source = self.node_input.source.instances[self.graph_instance]
            return self.source._multiplicity
        else:
            return 1

    def get_constness(self):
        if self.node_input.recursive:
            return True
        if self.node_input.connected:
            if self.source is None:
                self.source = self.node_input.source.instances[self.graph_instance]
            return self.source._constness
        else:
            if self.node_input._datatype == values.Event:
                return False
            return True

    def needs_event_counter_flush(self):
        return not self.node_input.connected and self.node_input._datatype == values.Event

    def flush_event_counter(self):
        if self.node_input._datatype == values.Event:
            self.event_value.reset_counter(self.event_buffer.count)
            self.event_buffer.reset_counter()

    def set_cast_function(self, to_type, from_type):
        if to_type is from_type:
            self.unset_cast_function()
        else:
            self.cast_function = to_type.cast_function_from(from_type)
            self.nsvm_cast_function = to_type.nsvm_cast_function_from(from_type)

    def unset_cast_function(self):
        self.cast_function = None
        self.nsvm_cast_function = None

    def _casted(self, value):
        if self.cast_function is not None:
            return self.cast_function(value)
        return value

    def _nsvm_casted(self, prog, value):
        if self.nsvm_cast_function is not None:
            return self.nsvm_cast_function(prog, value)
        return value

    def get_value(self, index):
        if self.node_input.recursive:
            result = values.Empty()
        elif not self.node_input.connected:
            if index != 0:
                raise RuntimeError(f"requested element with index {index} from static input")
            if self.node_input._datatype == values.Event:
                result = self.event_value
            else:
                result = self.node_input.value
        else:
            result = self.source.get_value(index)
        return self._casted(result)

    def get_nsvm_bundle(self, prog):
        if self.node_input.recursive:
            result = values.Empty().load_as_nsvm_constant(prog)
        elif not self.node_input.connected:
            if self.node_input._datatype == values.Event:
                indicator = prog.hidden_event_indicator_variable.nsvm_read(prog).value
                this_id = prog.load_int_constant(self.get_id())
                result = values.Event.wbundle(prog.cmpEqualInt(indicator, this_id))
            else:
                result = self.node_input.get_nsvm_bundle(prog)
        else:
            result = self.source.get_nsvm_bundle(prog)
            
        return self._nsvm_casted(prog, result)

    def reset_cached_compilation_feedback(self):
        self.cached_compilation_feedback = None

    def collect_compilation_feedback(self):
        new_feedback = (self.node_input.permanent_input_id, self.get_constness(), self.get_multiplicity(), self.get_effective_datatype().type_id)
        if new_feedback == self.cached_compilation_feedback:
            return None
        self.cached_compilation_feedback = new_feedback
        return new_feedback

    def get_id(self):
        result = id(self.event_buffer)
        if (result >= (1<<63)):
            result = result - (1<<64)
        return result

    def deregister(self):
        self.node_input.instances.pop(self.graph_instance)

class NodeOutputInstance():
    def __init__(self, graph_instance, node_output, node_instance):
        self.graph_instance = graph_instance
        self.node_output = node_output
        self.node_instance = node_instance

        self._datatype = node_output._datatype
        self._multiplicity = 1
        self._constness = False
        self.values = [self._datatype()]

        self.node_output.instances.update({self.graph_instance: self})

        self.reset_cached_compilation_feedback()

    def clone(self, node_output=None, node_instance=None):
        if node_output is None:
            node_output = self.node_output
        if node_instance is None:
            node_instance = self.node_instance

        new_instance = NodeOutputInstance(self.graph_instance, node_output, node_instance)
        new_instance.values = [value.clone() for value in self.values]
        new_instance._datatype = self._datatype
        new_instance._multiplicity = self._multiplicity
        new_instance._constness = self._constness

        return new_instance

    def set_constness(self, constness):
        self._constness = constness

    def set_multiplicity(self, multiplicity):
        self._multiplicity = multiplicity
        self.values = [self._datatype() for _ in range(self._multiplicity)]

    def set_datatype(self, datatype):
        self._datatype = datatype
        self.values = [self._datatype() for _ in range(self._multiplicity)]

    def get_value(self, index):
        return self.values[index]
    
    def set_value(self, index, value):
        self.values[index] = value

    def get_nsvm_bundle(self, prog):
        if self._constness or self.node_instance.deduction_error_state:
            if self in prog.cache:
                return prog.cache[self]

            if self._multiplicity == 1:
                wbundle = self.values[0].load_as_nsvm_constant(prog)
            else:
                wbundle = self._datatype.load_array_as_nsvm_constant(prog, self.values)
            prog.cache[self] = wbundle
            return wbundle
        else:
            return prog.cache[self]

    def set_nsvm_bundle(self, prog, bundle):
        assert not self._constness
        prog.cache[self] = bundle

    def reset_cached_compilation_feedback(self):
        self.cached_compilation_feedback = None

    def collect_compilation_feedback(self):
        new_feedback = (self.node_output.permanent_output_id, self._constness, self._multiplicity, self._datatype.type_id)
        if new_feedback == self.cached_compilation_feedback:
            return None
        self.cached_compilation_feedback = new_feedback
        return new_feedback

    def deregister(self):
        self.node_output.instances.pop(self.graph_instance)


class NodeStateInstance():
    def __init__(self, graph_instance, node_state, node_instance):
        self.graph_instance = graph_instance
        self.node_state = node_state
        self.node_instance = node_instance

        self._datatype = node_state._datatype
        self._multiplicity = 1
        self.values = [self._datatype(*node_state.value_args)]

        self.node_state.instances.update({self.graph_instance: self})

    def clone(self, node_state=None, node_instance=None):
        if node_state is None:
            node_state = self.node_state
        if node_instance is None:
            node_instance = self.node_instance

        new_instance = NodeStateInstance(self.graph_instance, node_state, node_instance)
        new_instance.values = [value.clone() for value in self.values]
        new_instance._datatype = self._datatype
        new_instance._multiplicity = self._multiplicity

        return new_instance

    def set_multiplicity(self, multiplicity):
        if multiplicity < self._multiplicity:
            self.values = self.values[:multiplicity]
        if multiplicity > self._multiplicity:
            self.values = self.values + [self._datatype(*self.node_state.value_args) for _ in range(multiplicity - self._multiplicity)]
        self._multiplicity = multiplicity

    def set_datatype(self, datatype):
        if datatype.can_cast_from(self._datatype):
            cast_function = datatype.cast_function_from(self._datatype)
            self.values = [cast_function(v) for v in self.values]
        else:
            self.values = [datatype() for _ in range(self._multiplicity)]
        self._datatype = datatype

    def get_value(self, index):
        return self.values[index]
    
    def set_value(self, index, value):
        self.values[index] = value

    def get_nsvm_bundle(self, prog):
        if self in prog.cache:
            return prog.cache[self]

        wbundle = prog.sbundles[self].read(prog)
        prog.cache[self] = wbundle
        return wbundle

    def set_nsvm_bundle(self, prog, bundle):
        prog.sbundles[self].write(prog, bundle)


    def load_from_nsvm(self, storage_buffers):
        self.values = [
            self._datatype(*[
                svalue.load_element_from_buffer(storage_buffers, i)
                for svalue in self.abstract_sbundle.values
            ])
            for i in range(self._multiplicity)
        ]

    def store_to_nsvm(self, storage_buffers):
        for i, value in enumerate(self.values):
            for field_name, svalue in zip(self._datatype.field_names, self.abstract_sbundle.values):
                svalue.store_element_to_buffer(storage_buffers, i, getattr(value, field_name))

    def deregister(self):
        self.node_state.instances.pop(self.graph_instance)


class NodeFeedbackInstance():
    def __init__(self, graph_instance, node_feedback, node_instance):
        self.graph_instance = graph_instance
        self.node_feedback = node_feedback
        self.node_instance = node_instance

        self._datatype = node_feedback._datatype
        self._multiplicity = 1
        self._constness = False
        self.values = [self._datatype()]

        # only used by nsvm backend, set by BufferAllocator
        self.abstract_fbundle = None

        self.node_feedback.instances.update({self.graph_instance: self})

        self.reset_cached_compilation_feedback()

    def clone(self, node_feedback=None, node_instance=None):
        if node_feedback is None:
            node_feedback = self.node_feedback
        if node_instance is None:
            node_instance = self.node_instance

        new_instance = NodeFeedbackInstance(self.graph_instance, node_feedback, node_instance)
        new_instance.values = [value.clone() for value in self.values]
        new_instance._datatype = self._datatype
        new_instance._multiplicity = self._multiplicity

        return new_instance

    def set_constness(self, constness):
        self._constness = constness

    def set_multiplicity(self, multiplicity):
        if multiplicity < self._multiplicity:
            self.values = self.values[:multiplicity]
        if multiplicity > self._multiplicity:
            self.values = self.values + [self._datatype() for _ in range(multiplicity - self._multiplicity)]
        self._multiplicity = multiplicity

    def set_datatype(self, datatype):
        self._datatype = datatype
        self._values = [self._datatype() for _ in range(self._multiplicity)]

    def get_value(self, index):
        return self.values[index]
    
    def set_value(self, index, value):
        self.values[index] = value

    def set_nsvm_bundle(self, prog, bundle):
        prog.fbundles[self].write(prog, bundle)

    def load_from_nsvm(self, feedback_buffers):
        self.values = [
            self._datatype(*[
                fvalue.load_element_from_buffer(feedback_buffers, i)
                for fvalue in self.abstract_fbundle.values
            ])
            for i in range(self._multiplicity)
        ]

    def store_to_nsvm(self, feedback_buffers):
        for i, value in enumerate(self.values):
            for field_name, fvalue in zip(self._datatype.field_names, self.abstract_fbundle.values):
                fvalue.store_element_to_buffer(feedback_buffers, i, getattr(value, field_name))

    def reset_cached_compilation_feedback(self):
        self.cached_compilation_feedback = None

    def collect_compilation_feedback(self, feedback_buffers):
        if self._constness:
            serialized_values = [v.generate_description() for v in self.values]
            new_feedback = (self.node_feedback.permanent_feedback_id, self._constness, self._multiplicity, self._datatype.type_id, serialized_values)
        else:
            bases = [fvalue.get_base(feedback_buffers) for fvalue in self.abstract_fbundle.values]
            new_feedback = (self.node_feedback.permanent_feedback_id, self._constness, self._multiplicity, self._datatype.type_id, bases)
        if new_feedback == self.cached_compilation_feedback:
            return None
        self.cached_compilation_feedback = new_feedback
        return new_feedback

    def deregister(self):
        self.node_feedback.instances.pop(self.graph_instance)