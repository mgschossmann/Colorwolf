import weakref
from . import _util

class Value:
    def __init__(self, program, nsvm_datatype, length):
        self.program = weakref.ref(program)
        self.nsvm_datatype = nsvm_datatype
        self.length = length
        self.allocation = None

    def needs_increment(self):
        return self.length != 1

    def __repr__(self):
        buffer_name = self.nsvm_datatype.name.lower() + "s"
        if self.allocation:
            return f"{buffer_name}[{self.allocation.start}..{self.allocation.start + self.allocation.length-1}]"
        else:
            return f"{buffer_name}[?..?]"


class IndexedValue(Value):
    def __init__(self, program, nsvm_datatype, length):
        super().__init__(program, nsvm_datatype, length)
        self.allocation_number = None

    def __repr__(self):
        buffer_name = self.nsvm_datatype.name.lower() + "s"
        if self.allocation and self.allocation_number is not None:
            return f"{buffer_name}{self.allocation_number}[{self.allocation.start}..{self.allocation.start + self.allocation.length-1}]"
        else:
            return f"{buffer_name}[?..?]"

    def get_base(self, buffers):
        return buffers.get_base(self.nsvm_datatype, self.allocation_number)

    def load_element_from_buffer(self, buffers, index):
        return buffers.load_element(self.nsvm_datatype, self.allocation_number, index)

    def store_element_to_buffer(self, buffers, index, value):
        return buffers.store_element(self.nsvm_datatype, self.allocation_number, index, value)

    def load_bytes_from_buffer(self, buffers, maxlen=None):
        length = self.length
        if maxlen is not None:
            length = min(self.length, maxlen)
        return buffers.load_bytes(self.nsvm_datatype, self.allocation_number, length)

    def store_bytes_to_buffer(self, buffers, values):
        return buffers.store_bytes(self.nsvm_datatype, self.allocation_number, values)

    def derive_for(self, program):
        new_value = self.__class__(program, self.nsvm_datatype, self.length)
        new_value.allocation = self.allocation
        new_value.allocation_number = self.allocation_number
        return new_value

class WorkingValue(Value):
    def __init__(self, program, nsvm_datatype, length, producer):
        super().__init__(program, nsvm_datatype, length)
        program.register_working_value(self)
        self.producer = producer
        self.readers = set()

    def __repr__(self):
        return f"v{self.producer.position}"

    def __add__(self, other):
        prog = self.program()
        return prog.add_wvalues(self.nsvm_datatype, self, other)

    def __sub__(self, other):
        prog = self.program()
        return prog.sub_wvalues(self.nsvm_datatype, self, other)

    def __mul__(self, other):
        prog = self.program()
        return prog.mul_wvalues(self.nsvm_datatype, self, other)

    def __lt__(self, other):
        prog = self.program()
        return prog.cmp_less_wvalues(self.nsvm_datatype, self, other)

    def __le__(self, other):
        prog = self.program()
        return prog.cmp_less_equal_wvalues(self.nsvm_datatype, self, other)

    def __ge__(self, other):
        prog = self.program()
        return prog.cmp_less_equal_wvalues(other.nsvm_datatype, other, self)

    def __gt__(self, other):
        prog = self.program()
        return prog.cmp_less_wvalues(other.nsvm_datatype, other, self)



class VariableValue(IndexedValue):
    def __init__(self, program, nsvm_datatype, length):
        super().__init__(program, nsvm_datatype, length)
        program.register_variable_value(self)
        self.readers = set()
        self.writers = set()

class ConstantValue(Value):
    def __init__(self, program, nsvm_datatype, length):
        super().__init__(program, nsvm_datatype, length)
        program.register_constant_value(self)

class StorageValue(IndexedValue):
    def __init__(self, program, nsvm_datatype, length):
        super().__init__(program, nsvm_datatype, length)
        program.register_storage_value(self)
        self.readers = set()
        self.writers = set()

class FeedbackValue(IndexedValue):
    def __init__(self, program, nsvm_datatype, length):
        super().__init__(program, nsvm_datatype, length)
        program.register_feedback_value(self)
        self.writers = set()


class ValueBundle:
    def __init__(self, datatype, *values):
        self.datatype = datatype

        assert self.datatype.supports_live
        assert len(values) == len(datatype.nsvm_datatypes)
        for value, nsvm_datatype in zip(values, datatype.nsvm_datatypes):
            assert isinstance(value, self.value_type)
            assert value.nsvm_datatype == nsvm_datatype

        self.length = _util.deduce_length(values)
        self.values = values

    def __getattr__(self, name):
        if name in self.datatype.field_names:
            index = self.datatype.field_names.index(name)
            return self.values[index]
        else:
            return super().__getattr__(name)

    def __init_subclass__(cls, *, value_type):
        cls.value_type = value_type

class WorkingValueBundle(ValueBundle, value_type=WorkingValue):
    pass

class VariableValueBundle(ValueBundle, value_type=VariableValue):
    def derive_for(self, program):
        new_values = [value.derive_for(program) for value in self.values] 
        return VariableValueBundle(self.datatype, *new_values)

    def read(self, prog):        
        wvalues = [prog.read_from_vvalue(value.nsvm_datatype, value) for value in self.values]
        return WorkingValueBundle(self.datatype, *wvalues)

    def read_elements(self, prog, indices_wvalue, fallback_wbundle):
        wvalues = [
            prog.read_elements_from_vvalue(vvalue.nsvm_datatype, vvalue, indices_wvalue, fallback_wvalue)
            for vvalue, fallback_wvalue in zip(self.values, fallback_wbundle.values)
        ]
        return WorkingValueBundle(self.datatype, *wvalues)

    def write(self, prog, wbundle):
        assert self.datatype is wbundle.datatype
        for vvalue, wvalue in zip(self.values, wbundle.values):
            prog.write_to_vvalue(vvalue.nsvm_datatype, vvalue, wvalue)

    def write_elements(self, prog, indices_wvalue, values_wbundle):
        assert self.datatype is values_wbundle.datatype
        for vvalue, wvalue in zip(self.values, values_wbundle.values):
            prog.write_elements_to_vvalue(vvalue.nsvm_datatype, vvalue, indices_wvalue, wvalue) 

class ConstantValueBundle(ValueBundle, value_type=ConstantValue):
    pass

class StorageValueBundle(ValueBundle, value_type=StorageValue):
    def derive_for(self, program):
        new_values = [value.derive_for(program) for value in self.values] 
        return StorageValueBundle(self.datatype, *new_values)

    def read(self, prog):        
        wvalues = [prog.read_from_svalue(value.nsvm_datatype, value) for value in self.values]
        return WorkingValueBundle(self.datatype, *wvalues)

    def write(self, prog, wbundle):
        assert self.datatype is wbundle.datatype
        for svalue, wvalue in zip(self.values, wbundle.values):
            prog.write_to_svalue(svalue.nsvm_datatype, svalue, wvalue)

class FeedbackValueBundle(ValueBundle, value_type=FeedbackValue):
    def derive_for(self, program):
        new_values = [value.derive_for(program) for value in self.values] 
        return FeedbackValueBundle(self.datatype, *new_values)

    def read(self, prog):        
        wvalues = [prog.read_from_fvalue(value.nsvm_datatype, value) for value in self.values]
        return WorkingValueBundle(self.datatype, *wvalues)

    def write(self, prog, wbundle):
        assert self.datatype is wbundle.datatype
        for fvalue, wvalue in zip(self.values, wbundle.values):
            prog.write_to_fvalue(fvalue.nsvm_datatype, fvalue, wvalue)
