import ctypes

from .nsvm import Datatype, StructIndexedBuffers
from .allocation import Allocation

class _NumberAllocator:
    def __init__(self):
        self._num_numbers = 0        # also counting free ones
        self._free_numbers = []

    def allocate_number(self):
        if len(self._free_numbers):
            result = min(self._free_numbers)
            self._free_numbers.remove(result)
        else:
            result = self._num_numbers
            self._num_numbers += 1

        return result

    def free_number(self, number):
        self._free_numbers.append(number)
        while self._num_numbers - 1 in self._free_numbers:
            self._free_numbers.remove(self._num_numbers - 1)
            self._num_numbers -= 1


class IndexedBufferAllocator:
    """
        This class contains the operations to allocate space in the indexed_buffer fields.
        Instances of this class can be passed in the program argument of IndexedValue to create
        abstract variable/storage/feedback values.
    """

    def __init__(self):
        self.int_number_allocator = _NumberAllocator()
        self.double_number_allocator = _NumberAllocator()

        self.int_values = {}
        self.double_values = {}

    def _allocate_for_type(self, datatype, number_allocator, values):
        buffer_size = 0
        bases = [0] * number_allocator._num_numbers

        for allocation_number in range(number_allocator._num_numbers):
            if allocation_number in values and values[allocation_number] is not None:
                value = values[allocation_number]
                bases[allocation_number] = buffer_size
                buffer_size += value.length
                value.allocation = Allocation(datatype, 0, value.length)
            else:
                bases[allocation_number] = 0

        return buffer_size, bases

    def allocate(self, num_buffers=1):
        self.int_buffer_size, int_bases = self._allocate_for_type(Datatype.INT, self.int_number_allocator, self.int_values)
        self.double_buffer_size, double_bases = self._allocate_for_type(Datatype.DOUBLE, self.double_number_allocator, self.double_values)

        buffers = []

        int_bases_c = (ctypes.c_uint32 * len(int_bases))(*int_bases)
        double_bases_c = (ctypes.c_uint32 * len(double_bases))(*double_bases)

        for _ in range(num_buffers):
            int_buffer_c = (ctypes.c_int64 * self.int_buffer_size)()
            double_buffer_c = (ctypes.c_double * self.double_buffer_size)()

            buffers.append(StructIndexedBuffers(int_buffer_c, double_buffer_c, int_bases_c, double_bases_c))

        if num_buffers == 1:
            return buffers[0]
        return buffers

    def register_variable_value(self, value):
        self.register_value(value)

    def register_storage_value(self, value):
        self.register_value(value)

    def register_feedback_value(self, value):
        self.register_value(value)

    def register_value(self, value):
        if value.nsvm_datatype == Datatype.INT:
            allocation_number = self.int_number_allocator.allocate_number()
            value.allocation_number = allocation_number
            self.int_values[allocation_number] = value
        elif value.nsvm_datatype == Datatype.DOUBLE:
            allocation_number = self.double_number_allocator.allocate_number()
            value.allocation_number = allocation_number
            self.double_values[allocation_number] = value
        else:
            raise RuntimeError("unknown nsvm_datatype found")

    def deregister_value(self, value):
        if value.nsvm_datatype == Datatype.INT:
            self.int_values[value.allocation_number] = None
            self.int_number_allocator.free_number(value.allocation_number)
        elif value.nsvm_datatype == Datatype.DOUBLE:
            self.double_values[value.allocation_number] = None
            self.double_number_allocator.free_number(value.allocation_number)
        else:
            raise RuntimeError("unknown nsvm_datatype found")

        value.allocation = None
        value.allocation_number = None

    def copy_buffers(self, destination, source):
        destination.copy_buffers_from(source, self.int_buffer_size, self.double_buffer_size)


class VariableAllocator(IndexedBufferAllocator):
    def __init__(self, initial_variables):
        super().__init__()
        self.variables = set()

        for variable in initial_variables:
            self.add_variable(variable)

    def add_variable(self, variable):
        variable.abstract_vbundle = variable.datatype.create_vbundle(self, variable.length)
        self.variables.add(variable)

    def remove_variable(self, variable):
        for value in variable.abstract_vbundle.values:
            self.deregister_value(value)
        self.variables.remove(variable)


class StorageAllocator(IndexedBufferAllocator):
    def __init__(self, initial_state_instances):
        super().__init__()
        self.state_instances = set()

        for state in initial_state_instances:
            self.add_state_instance(state)

    def add_state_instance(self, state_instance):
        state_instance.abstract_sbundle = state_instance._datatype.create_sbundle(self, state_instance._multiplicity)
        self.state_instances.add(state_instance)

    def remove_state_instance(self, state_instance):
        for value in state_instance.abstract_sbundle.values:
            self.deregister_value(value)
        self.state_instances.remove(state_instance)


class FeedbackAllocator(IndexedBufferAllocator):
    def __init__(self, initial_feedback_instances):
        super().__init__()
        self.feedback_instances = set()

        for feedback in initial_feedback_instances:
            self.add_feedback_instance(feedback)

    def add_feedback_instance(self, feedback_instance):
        feedback_instance.abstract_fbundle = feedback_instance._datatype.create_fbundle(self, feedback_instance._multiplicity)
        self.feedback_instances.add(feedback_instance)

    def remove_feedback_instance(self, feedback_instance):
        for value in feedback_instance.abstract_fbundle.values:
            self.deregister_value(value)
        self.feedback_instances.remove(feedback_instance)
