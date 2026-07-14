from engine import values

from common import model

from engine.replayed_object import ReplayedObject, replayedmethod

class Variable(model.Variable, ReplayedObject):
    all_datatypes_by_id = values.all_datatypes_by_id

    def __init__(self, name, datatype_id, pipeline, variable_id, input_path="", output_path="", length=1):
        super().__init__(name, datatype_id, pipeline, variable_id, input_path, output_path, length)

        self._storage_valid = False
        self._setup_storage()

        # vbundle containing allocation info, but not bound to any program
        # used to derive the vbundles that are bound to programs
        self.abstract_vbundle = None

        self.last_datatype_id = None
        self.last_length = None
        self.last_abstract_vbundle = None

    def _setup_storage(self):
        self.values = [self.datatype() for _ in range(self.length)]
        self.next_values = [self.datatype() for _ in range(self.length)]
        self.initial_values = [self.datatype() for _ in range(self.length)]
        self.last_final_values = [self.datatype() for _ in range(self.length)]
        self.output_changed = True
        self.initial_values_changed = True

    def _update_storage_if_needed(self):
        if not self._storage_valid:
            self._setup_storage()
            self.pipeline.invalidate_compiled_functions()
            self.pipeline.invalidate_variable_allocation(reset=True)
            self._storage_valid = True

    @replayedmethod
    def set_name(self, name: str):
        return super().set_name(name)

    @replayedmethod
    def set_datatype(self, datatype_id: model.values.DatatypeId):
        if super().set_datatype(datatype_id):
            self._storage_valid = False
            return True
        return False

    @replayedmethod
    def set_length(self, length: int):
        if super().set_length(length):
            self._storage_valid = False
            return True
        return False

    @replayedmethod
    def set_input_path(self, input_path: str):
        return super().set_input_path(input_path)

    @replayedmethod
    def set_output_path(self, output_path: str):
        return super().set_output_path(output_path)


    def reset_event_counter(self):
        if self.datatype == values.Event:
            changed = False
            for value in self.initial_values:
                changed = value.reset_counter() or changed
            self.initial_values_changed = changed

    def dispatch_osc_message(self, message):
        if self.datatype == values.Event:
            if self.length == 1:
                value = values.Integer.from_osc_message(message)
                if value is not None and value.value >= 0:
                    self.initial_values[0].increment_counter(value.value)
                    self.initial_values_changed = True
            else:
                msg_values = values.Integer.array_from_osc_message(message, self.length)
                if msg_values is not None:
                    for event_ctr, msg_value in zip(self.values, msg_values):
                        if msg_value.value >= 0:
                            event_ctr.increment_counter(msg_value.value)
                            self.initial_values_changed = True
        else:
            if self.length == 1:
                value = self.datatype.from_osc_message(message)
                if value is not None:
                    self.initial_values = [value]
                    self.initial_values_changed = True
            else:
                msg_value = self.datatype.array_from_osc_message(message, self.length)
                if msg_value is not None:
                    self.initial_values = msg_value
                    self.initial_values_changed = True

    def dispatch_osc_message_to_element(self, message, index):
        if index >= self.length:
            return
        if self.datatype == values.Event:
            value = values.Integer.from_osc_message(message)
            if value is not None and value.value >= 0:
                self.initial_values[index].increment_counter(value.value)
                self.initial_values_changed = True
        else:
            value = self.datatype.from_osc_message(message)
            if value is not None:
                self.initial_values[index] = value
                self.initial_values_changed = True

    def set_abstract_vbundle(self, abstract_vbundle):
        self.abstract_vbundle = abstract_vbundle

    def nsvm_read(self, prog):
        return prog.vbundles[self].read(prog)

    def nsvm_read_elements(self, prog, indices, fallback_values):
        return prog.vbundles[self].read_elements(prog, indices, fallback_values)

    def nsvm_write(self, prog, wbundle):
        prog.vbundles[self].write(prog, wbundle)

    def nsvm_write_elements(self, prog, indices, element_values):
        prog.vbundles[self].write_elements(prog, indices, element_values)

    def load_from_nsvm(self, variable_buffers):
        self.values = [
            self.datatype(*[
                vvalue.load_element_from_buffer(variable_buffers, i)
                for vvalue in self.abstract_vbundle.values
            ])
            for i in range(self.length)
        ]

    def store_to_nsvm(self, variable_buffers):
        for i, value in enumerate(self.values):
            for field_name, vvalue in zip(self.datatype.field_names, self.abstract_vbundle.values):
                vvalue.store_element_to_buffer(variable_buffers, i, getattr(value, field_name))
