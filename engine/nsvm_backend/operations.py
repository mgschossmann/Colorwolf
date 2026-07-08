import abc as _abc

from . import _util
from .nsvm.opcodes import Opcode as _Opcode
from .live_values import WorkingValue as _WorkingValue
from .live_values import VariableValue as _VariableValue
from .live_values import ConstantValue as _ConstantValue
from .live_values import StorageValue as _StorageValue
from .live_values import FeedbackValue as _FeedbackValue
from .nsvm import Datatype as _Datatype

_INT = _Datatype.INT
_DOUBLE = _Datatype.DOUBLE

class _BaseOperation(_abc.ABC):
    def __init__(self, program, length):
        self.program = program
        self.length = length
        self.result = None
        self.position = None
        self.required_extent = None

    def __repr__(self):
        return self.__class__.__name__ + "()"

    def encode_destination(self, struct_operation, value):
        struct_operation.dst_index = value.allocation.start

    def encode_source_arg(self, struct_operation, argument_number, value):
        if argument_number not in [1, 2, 3]:
            raise ValueError("argument_number must be in [1, 2, 3]")
            
        if argument_number == 1:
            if value.needs_increment():
                struct_operation.opcode_and_increment |= 1
            struct_operation.src_index1 = value.allocation.start
        if argument_number == 2:
            if value.needs_increment():
                struct_operation.opcode_and_increment |= 2
            struct_operation.src_index2 = value.allocation.start
        if argument_number == 3:
            if value.needs_increment():
                struct_operation.opcode_and_increment |= 4
            struct_operation.aux_index = value.allocation.start

    @_abc.abstractmethod
    def fill_struct_operation(self, struct_operation):
        struct_operation.opcode_and_increment = self.opcode << 3
        struct_operation.length = self.length


class _BasicOperation(_BaseOperation):
    def __init_subclass__(cls, *, opcode, restype, argtypes):
        cls.opcode = opcode
        cls.restype = restype
        cls.argtypes = argtypes

    def __init__(self, program, *arguments, additional_length=1):
        assert len(arguments) <= 3
        assert len(arguments) == len(self.argtypes)
        for value, nsvm_datatype in zip(arguments, self.argtypes):
            assert isinstance(value, _WorkingValue)
            assert value.nsvm_datatype == nsvm_datatype

        length = _util.deduce_length(arguments, initial=additional_length)
        super().__init__(program, length)

        self.arguments = arguments
        for argument in arguments:
            argument.readers.add(self)
        self.result = _WorkingValue(program, self.restype, self.length, self)

    def __repr__(self):
        args = ", ".join([repr(arg) for arg in self.arguments])
        return f"{self.result} = {self.length} x {self.__class__.__name__}({args})"

    def fill_struct_operation(self, struct_operation):
        super().fill_struct_operation(struct_operation)
        self.encode_destination(struct_operation, self.result)
        for i, arg in enumerate(self.arguments):
            self.encode_source_arg(struct_operation, i+1, arg)


class _SingleConstantOperation(_BaseOperation):
    def __init_subclass__(cls, *, opcode, datatype):
        cls.opcode = opcode
        cls.restype = datatype

    def __init__(self, program, value, *, additional_length=1):
        super().__init__(program, additional_length)
        self.value = value
        self.result = _WorkingValue(program, self.restype, self.length, self)

    def __repr__(self):
        return f"{self.result} = {self.length} x {self.__class__.__name__}({self.value})"

    def fill_struct_operation(self, struct_operation):
        super().fill_struct_operation(struct_operation)
        self.encode_destination(struct_operation, self.result)
        if self.restype == _INT:
            struct_operation.int_imm = self.value
        if self.restype == _DOUBLE:
            struct_operation.double_imm = self.value


class _ReadOperation(_BaseOperation):
    def __init_subclass__(cls, *, opcode, datatype, valuetype):
        cls.opcode = opcode
        cls.restype = datatype
        cls._valuetype = valuetype

    def __init__(self, program, source_value, *, additional_length=1):
        assert isinstance(source_value, self._valuetype)
        assert source_value.nsvm_datatype == self.restype

        length = _util.deduce_length([source_value], initial=additional_length)
        super().__init__(program, length)
        self.source_value = source_value
        self.source_value.readers.add(self)
        self.result = _WorkingValue(program, self.restype, self.length, self)

    def __repr__(self):
        return f"{self.result} = {self.length} x {self.__class__.__name__}({self.source_value})"

    def fill_struct_operation(self, struct_operation):
        super().fill_struct_operation(struct_operation)
        struct_operation.src_index1 = self.source_value.allocation_number
        self.encode_source_arg(struct_operation, 2, self.source_value)
        self.encode_destination(struct_operation, self.result)
        

class _WriteOperation(_BaseOperation):
    def __init_subclass__(cls, *, opcode, datatype, valuetype):
        cls.opcode = opcode
        cls.restype = datatype
        cls._valuetype = valuetype

    def __init__(self, program, destination_value, source_value):
        assert isinstance(destination_value, self._valuetype)
        assert isinstance(source_value, _WorkingValue)
        assert destination_value.nsvm_datatype == self.restype
        assert source_value.nsvm_datatype == self.restype
        assert source_value.length == 1 or source_value.length == destination_value.length

        super().__init__(program, destination_value.length)
        self.destination_value = destination_value
        self.source_value = source_value
        self.destination_value.writers.add(self)
        self.source_value.readers.add(self)

    def __repr__(self):
        return f"{self.length} x {self.__class__.__name__}({self.destination_value}, {self.source_value})"

    def fill_struct_operation(self, struct_operation):
        super().fill_struct_operation(struct_operation)
        struct_operation.src_index1 = self.destination_value.allocation_number
        self.encode_destination(struct_operation, self.destination_value)
        self.encode_source_arg(struct_operation, 2, self.source_value)



class _ReadElementOperation(_BaseOperation):
    def __init_subclass__(cls, *, opcode, datatype):
        cls.opcode = opcode
        cls.restype = datatype

    def __init__(self, program, variable_value, indices_value, fallback_value, *, additional_length=1):
        assert isinstance(variable_value, _VariableValue)
        assert isinstance(indices_value, _WorkingValue)
        assert isinstance(fallback_value, _WorkingValue)
        assert variable_value.nsvm_datatype == self.restype
        assert fallback_value.nsvm_datatype == self.restype

        length = _util.deduce_length([indices_value, fallback_value], initial=additional_length)
        super().__init__(program, length)
        self.required_extent = variable_value.length
        self.variable_value = variable_value
        self.indices_value = indices_value
        self.fallback_value = fallback_value
        self.variable_value.readers.add(self)
        self.indices_value.readers.add(self)
        self.fallback_value.readers.add(self)
        self.result = _WorkingValue(program, self.restype, self.length, self)


    def __repr__(self):
        args = f"{self.variable_value} @ {self.indices_value} else {self.fallback_value}"
        return f"{self.result} = {self.length} x {self.__class__.__name__}({args})"

    def fill_struct_operation(self, struct_operation):
        super().fill_struct_operation(struct_operation)
        if self.variable_value.needs_increment():
            struct_operation.opcode_and_increment |= 1
        struct_operation.src_index1 = self.variable_value.allocation_number
        self.encode_source_arg(struct_operation, 2, self.indices_value)
        self.encode_source_arg(struct_operation, 3, self.fallback_value)
        self.encode_destination(struct_operation, self.result)


class _WriteElementOperation(_BaseOperation):
    def __init_subclass__(cls, *, opcode, datatype):
        cls.opcode = opcode
        cls._datatype = datatype

    def __init__(self, program, variable_value, indices_value, source_value, *, additional_length=1):
        assert isinstance(variable_value, _VariableValue)
        assert isinstance(indices_value, _WorkingValue)
        assert isinstance(source_value, _WorkingValue)
        assert variable_value.nsvm_datatype == self._datatype
        assert source_value.nsvm_datatype == self._datatype

        length = _util.deduce_length([indices_value, source_value], initial=additional_length)
        super().__init__(program, length)
        self.required_extent = variable_value.length
        self.variable_value = variable_value
        self.indices_value = indices_value
        self.source_value = source_value
        self.variable_value.writers.add(self)
        self.indices_value.readers.add(self)
        self.source_value.readers.add(self)

    def __repr__(self):
        args = f"{self.variable_value} @ {self.indices_value}, {self.source_value}"
        return f"{self.length} x {self.__class__.__name__}({args})"

    def fill_struct_operation(self, struct_operation):
        super().fill_struct_operation(struct_operation)
        struct_operation.dst_index = self.variable_value.allocation_number
        self.encode_source_arg(struct_operation, 1, self.source_value)
        self.encode_source_arg(struct_operation, 2, self.indices_value)


class _ReadArrayElementOperation(_BaseOperation):
    def __init_subclass__(cls, *, opcode, datatype):
        cls.opcode = opcode
        cls.restype = datatype

    def __init__(self, program, array_value, indices_value, fallback_value, *, additional_length=1):
        assert isinstance(array_value, _WorkingValue)
        assert isinstance(indices_value, _WorkingValue)
        assert isinstance(fallback_value, _WorkingValue)
        assert array_value.nsvm_datatype == self.restype
        assert fallback_value.nsvm_datatype == self.restype

        length = _util.deduce_length([indices_value, fallback_value], initial=additional_length)
        super().__init__(program, length)
        self.required_extent = array_value.length
        self.array_value = array_value
        self.indices_value = indices_value
        self.fallback_value = fallback_value
        self.array_value.readers.add(self)
        self.indices_value.readers.add(self)
        self.fallback_value.readers.add(self)
        self.result = _WorkingValue(program, self.restype, self.length, self)


    def __repr__(self):
        args = f"{self.array_value} @ {self.indices_value} else {self.fallback_value}"
        return f"{self.result} = {self.length} x {self.__class__.__name__}({args})"

    def fill_struct_operation(self, struct_operation):
        super().fill_struct_operation(struct_operation)
        self.encode_source_arg(struct_operation, 1, self.array_value)
        self.encode_source_arg(struct_operation, 2, self.indices_value)
        self.encode_source_arg(struct_operation, 3, self.fallback_value)
        self.encode_destination(struct_operation, self.result)


class _ReplaceArrayElementOperation(_BaseOperation):
    def __init_subclass__(cls, *, opcode, datatype):
        cls.opcode = opcode
        cls.restype = datatype

    def __init__(self, program, array_value, indices_value, replacement_value, *, additional_length=1):
        assert isinstance(array_value, _WorkingValue)
        assert isinstance(indices_value, _WorkingValue)
        assert isinstance(replacement_value, _WorkingValue)
        assert array_value.nsvm_datatype == self.restype
        assert replacement_value.nsvm_datatype == self.restype

        length = _util.deduce_length([indices_value, replacement_value], initial=additional_length)
        super().__init__(program, length)
        self.required_extent = array_value.length
        self.array_value = array_value
        self.indices_value = indices_value
        self.replacement_value = replacement_value
        self.array_value.readers.add(self)
        self.indices_value.readers.add(self)
        self.replacement_value.readers.add(self)

        self.result = _WorkingValue(program, self.restype, self.required_extent, self)

    def __repr__(self):
        args = f"{self.array_value} @ {self.indices_value}, {self.replacement_value}"
        return f"{self.result} = {self.length} x {self.__class__.__name__}({args})"

    def fill_struct_operation(self, struct_operation):
        super().fill_struct_operation(struct_operation)
        self.encode_destination(struct_operation, self.result)
        self.encode_source_arg(struct_operation, 1, self.replacement_value)
        self.encode_source_arg(struct_operation, 2, self.indices_value)
        self.encode_source_arg(struct_operation, 3, self.array_value)


class _ReadConstantOperation(_BaseOperation):
    def __init_subclass__(cls, *, opcode, datatype):
        cls.opcode = opcode
        cls.restype = datatype

    def __init__(self, program, source_value, *, additional_length=1):
        assert isinstance(source_value, _ConstantValue)
        assert source_value.nsvm_datatype == self.restype

        length = _util.deduce_length([source_value], initial=additional_length)
        super().__init__(program, length)
        self.source_value = source_value
        self.result = _WorkingValue(program, self.restype, self.length, self)

    def __repr__(self):
        return f"{self.result} = {self.length} x {self.__class__.__name__}({self.source_value})"

    def fill_struct_operation(self, struct_operation):
        super().fill_struct_operation(struct_operation)
        self.encode_destination(struct_operation, self.result)
        self.encode_source_arg(struct_operation, 1, self.source_value)


class _ConcatenateOperation(_BaseOperation):
    def __init_subclass__(cls, *, opcode, datatype):
        cls.opcode = opcode
        cls.restype = datatype

    def __init__(self, program, value1, value2, *, additional_length1=1, additional_length2=1):
        self.length1 = _util.deduce_length([value1], initial=additional_length1)
        self.length2 = _util.deduce_length([value2], initial=additional_length2)
        super().__init__(program, self.length1)
        self.value1 = value1
        self.value2 = value2
        self.value1.readers.add(self)
        self.value2.readers.add(self)
        self.result = _WorkingValue(program, self.restype, self.length1 + self.length2, self)

    def __repr__(self):
        args = f"{self.value1}, {self.value2}"
        return f"{self.result} = {self.length1} + {self.length2} x {self.__class__.__name__}({args})"

    def fill_struct_operation(self, struct_operation):
        super().fill_struct_operation(struct_operation)
        self.encode_destination(struct_operation, self.result)
        self.encode_source_arg(struct_operation, 1, self.value1)
        self.encode_source_arg(struct_operation, 2, self.value2)
        struct_operation.aux_length = self.length2


class _RepeatOperation(_BaseOperation):
    def __init_subclass__(cls, *, opcode, datatype):
        cls.opcode = opcode
        cls.restype = datatype

    def __init__(self, program, value, num_repetitions, *, additional_length=1):
        input_length = _util.deduce_length([value], initial=additional_length)
        super().__init__(program, input_length)
        self.value = value
        self.value.readers.add(self)
        self.num_repetitions = num_repetitions
        self.result = _WorkingValue(program, self.restype, self.length * num_repetitions, self)

    def __repr__(self):
        return f"{self.result} = {self.length} * {self.num_repetitions} x {self.__class__.__name__}({self.value})"

    def fill_struct_operation(self, struct_operation):
        super().fill_struct_operation(struct_operation)
        self.encode_destination(struct_operation, self.result)
        self.encode_source_arg(struct_operation, 1, self.value)
        struct_operation.aux_length = self.num_repetitions


class SetExtent(_BaseOperation):
    opcode = _Opcode.SET_EXTENT
    
    def __init__(self, program, value):
        super().__init__(program, value)

    def __repr__(self):
        return f"{self.__class__.__name__}({self.length})"
        
    def fill_struct_operation(self, struct_operation):
        super().fill_struct_operation(struct_operation)

class CopyInt(_BasicOperation, opcode=_Opcode.COPY_INT, restype=_INT, argtypes=[_INT]):
    pass

class CopyDouble(_BasicOperation, opcode=_Opcode.COPY_DOUBLE, restype=_DOUBLE, argtypes=[_DOUBLE]):
    pass

class SingleIntConstant(_SingleConstantOperation, opcode=_Opcode.SINGLE_INT_CONSTANT, datatype=_INT):
    pass

class SingleDoubleConstant(_SingleConstantOperation, opcode=_Opcode.SINGLE_DOUBLE_CONSTANT, datatype=_DOUBLE):
    pass

class ReadIntVariable(_ReadOperation, opcode=_Opcode.READ_INT_VARIABLE, datatype=_INT, valuetype=_VariableValue):
    pass

class ReadDoubleVariable(_ReadOperation, opcode=_Opcode.READ_DOUBLE_VARIABLE, datatype=_DOUBLE, valuetype=_VariableValue):
    pass

class WriteIntVariable(_WriteOperation, opcode=_Opcode.WRITE_INT_VARIABLE, datatype=_INT, valuetype=_VariableValue):
    pass

class WriteDoubleVariable(_WriteOperation, opcode=_Opcode.WRITE_DOUBLE_VARIABLE, datatype=_DOUBLE, valuetype=_VariableValue):
    pass

class ReadIntVariableElement(_ReadElementOperation, opcode=_Opcode.READ_INT_VARIABLE_ELEMENT, datatype=_INT):
    pass

class ReadDoubleVariableElement(_ReadElementOperation, opcode=_Opcode.READ_DOUBLE_VARIABLE_ELEMENT, datatype=_DOUBLE):
    pass

class WriteIntVariableElement(_WriteElementOperation, opcode=_Opcode.WRITE_INT_VARIABLE_ELEMENT, datatype=_INT):
    pass

class WriteDoubleVariableElement(_WriteElementOperation, opcode=_Opcode.WRITE_DOUBLE_VARIABLE_ELEMENT, datatype=_DOUBLE):
    pass

class ReadIntArrayElement(_ReadArrayElementOperation, opcode=_Opcode.READ_INT_ARRAY_ELEMENT, datatype=_INT):
    pass

class ReadDoubleArrayElement(_ReadArrayElementOperation, opcode=_Opcode.READ_DOUBLE_ARRAY_ELEMENT, datatype=_DOUBLE):
    pass

class ReplaceIntArrayElement(_ReplaceArrayElementOperation, opcode=_Opcode.REPLACE_INT_ARRAY_ELEMENT, datatype=_INT):
    pass

class ReplaceDoubleArrayElement(_ReplaceArrayElementOperation, opcode=_Opcode.REPLACE_DOUBLE_ARRAY_ELEMENT, datatype=_DOUBLE):
    pass

class ReadIntStorage(_ReadOperation, opcode=_Opcode.READ_INT_STORAGE, datatype=_INT, valuetype=_StorageValue):
    pass

class ReadDoubleStorage(_ReadOperation, opcode=_Opcode.READ_DOUBLE_STORAGE, datatype=_DOUBLE, valuetype=_StorageValue):
    pass

class WriteIntStorage(_WriteOperation, opcode=_Opcode.WRITE_INT_STORAGE, datatype=_INT, valuetype=_StorageValue):
    pass

class WriteDoubleStorage(_WriteOperation, opcode=_Opcode.WRITE_DOUBLE_STORAGE, datatype=_DOUBLE, valuetype=_StorageValue):
    pass

class ReadIntConstant(_ReadConstantOperation, opcode=_Opcode.READ_INT_CONSTANT, datatype=_INT):
    pass

class ReadDoubleConstant(_ReadConstantOperation, opcode=_Opcode.READ_DOUBLE_CONSTANT, datatype=_DOUBLE):
    pass

class WriteIntFeedback(_WriteOperation, opcode=_Opcode.WRITE_INT_FEEDBACK, datatype=_INT, valuetype=_FeedbackValue):
    pass

class WriteDoubleFeedback(_WriteOperation, opcode=_Opcode.WRITE_DOUBLE_FEEDBACK, datatype=_DOUBLE, valuetype=_FeedbackValue):
    pass

class ConcatenateInt(_ConcatenateOperation, opcode=_Opcode.CONCATENATE_INT, datatype=_INT):
    pass

class ConcatenateDouble(_ConcatenateOperation, opcode=_Opcode.CONCATENATE_DOUBLE, datatype=_DOUBLE):
    pass

class RepeatInt(_RepeatOperation, opcode=_Opcode.REPEAT_INT, datatype=_INT):
    pass

class RepeatDouble(_RepeatOperation, opcode=_Opcode.REPEAT_DOUBLE, datatype=_DOUBLE):
    pass

class RepeatSingleInt(_RepeatOperation, opcode=_Opcode.REPEAT_SINGLE_INT, datatype=_INT):
    pass

class RepeatSingleDouble(_RepeatOperation, opcode=_Opcode.REPEAT_SINGLE_DOUBLE, datatype=_DOUBLE):
    pass

class ReverseInt(_BasicOperation, opcode=_Opcode.REVERSE_INT, restype=_INT, argtypes=[_INT]):
    pass

class ReverseDouble(_BasicOperation, opcode=_Opcode.REVERSE_DOUBLE, restype=_DOUBLE, argtypes=[_DOUBLE]):
    pass

class ChooseInt(_BasicOperation, opcode=_Opcode.CHOOSE_INT, restype=_INT, argtypes=[_INT, _INT, _INT]):
    pass

class ChooseDouble(_BasicOperation, opcode=_Opcode.CHOOSE_DOUBLE, restype=_DOUBLE, argtypes=[_DOUBLE, _DOUBLE, _INT]):
    pass

class BoolAnd(_BasicOperation, opcode=_Opcode.BOOL_AND, restype=_INT, argtypes=[_INT, _INT]):
    pass

class BoolNand(_BasicOperation, opcode=_Opcode.BOOL_NAND, restype=_INT, argtypes=[_INT, _INT]):
    pass

class BoolOr(_BasicOperation, opcode=_Opcode.BOOL_OR, restype=_INT, argtypes=[_INT, _INT]):
    pass

class BoolNor(_BasicOperation, opcode=_Opcode.BOOL_NOR, restype=_INT, argtypes=[_INT, _INT]):
    pass

class BoolXor(_BasicOperation, opcode=_Opcode.BOOL_XOR, restype=_INT, argtypes=[_INT, _INT]):
    pass

class BoolNot(_BasicOperation, opcode=_Opcode.BOOL_NOT, restype=_INT, argtypes=[_INT]):
    pass

class Round(_BasicOperation, opcode=_Opcode.ROUND, restype=_INT, argtypes=[_DOUBLE]):
    pass

class Roundeven(_BasicOperation, opcode=_Opcode.ROUNDEVEN, restype=_INT, argtypes=[_DOUBLE]):
    pass

class Floor(_BasicOperation, opcode=_Opcode.FLOOR, restype=_INT, argtypes=[_DOUBLE]):
    pass

class Ceil(_BasicOperation, opcode=_Opcode.CEIL, restype=_INT, argtypes=[_DOUBLE]):
    pass

class Truncate(_BasicOperation, opcode=_Opcode.TRUNCATE, restype=_INT, argtypes=[_DOUBLE]):
    pass

class IntToDouble(_BasicOperation, opcode=_Opcode.INT_TO_DOUBLE, restype=_DOUBLE, argtypes=[_INT]):
    pass

class AddInt(_BasicOperation, opcode=_Opcode.ADD_INT, restype=_INT, argtypes=[_INT, _INT]):
    pass

class SubInt(_BasicOperation, opcode=_Opcode.SUB_INT, restype=_INT, argtypes=[_INT, _INT]):
    pass

class MulInt(_BasicOperation, opcode=_Opcode.MUL_INT, restype=_INT, argtypes=[_INT, _INT]):
    pass

class DivInt(_BasicOperation, opcode=_Opcode.DIV_INT, restype=_INT, argtypes=[_INT, _INT]):
    pass

class ModInt(_BasicOperation, opcode=_Opcode.MOD_INT, restype=_INT, argtypes=[_INT, _INT]):
    pass

class MinInt(_BasicOperation, opcode=_Opcode.MIN_INT, restype=_INT, argtypes=[_INT, _INT]):
    pass

class MaxInt(_BasicOperation, opcode=_Opcode.MAX_INT, restype=_INT, argtypes=[_INT, _INT]):
    pass

class CmpEqualInt(_BasicOperation, opcode=_Opcode.CMP_EQUAL_INT, restype=_INT, argtypes=[_INT, _INT]):
    pass

class CmpLessEqualInt(_BasicOperation, opcode=_Opcode.CMP_LESS_EQUAL_INT, restype=_INT, argtypes=[_INT, _INT]):
    pass

class CmpLessInt(_BasicOperation, opcode=_Opcode.CMP_LESS_INT, restype=_INT, argtypes=[_INT, _INT]):
    pass

class AbsInt(_BasicOperation, opcode=_Opcode.ABS_INT, restype=_INT, argtypes=[_INT]):
    pass

class AddDouble(_BasicOperation, opcode=_Opcode.ADD_DOUBLE, restype=_DOUBLE, argtypes=[_DOUBLE, _DOUBLE]):
    pass

class SubDouble(_BasicOperation, opcode=_Opcode.SUB_DOUBLE, restype=_DOUBLE, argtypes=[_DOUBLE, _DOUBLE]):
    pass

class MulDouble(_BasicOperation, opcode=_Opcode.MUL_DOUBLE, restype=_DOUBLE, argtypes=[_DOUBLE, _DOUBLE]):
    pass

class DivDouble(_BasicOperation, opcode=_Opcode.DIV_DOUBLE, restype=_DOUBLE, argtypes=[_DOUBLE, _DOUBLE]):
    pass

class ModDouble(_BasicOperation, opcode=_Opcode.MOD_DOUBLE, restype=_DOUBLE, argtypes=[_DOUBLE, _DOUBLE]):
    pass

class MinDouble(_BasicOperation, opcode=_Opcode.MIN_DOUBLE, restype=_DOUBLE, argtypes=[_DOUBLE, _DOUBLE]):
    pass

class MaxDouble(_BasicOperation, opcode=_Opcode.MAX_DOUBLE, restype=_DOUBLE, argtypes=[_DOUBLE, _DOUBLE]):
    pass

class CmpEqualDouble(_BasicOperation, opcode=_Opcode.CMP_EQUAL_DOUBLE, restype=_INT, argtypes=[_DOUBLE, _DOUBLE]):
    pass

class CmpLessEqualDouble(_BasicOperation, opcode=_Opcode.CMP_LESS_EQUAL_DOUBLE, restype=_INT, argtypes=[_DOUBLE, _DOUBLE]):
    pass

class CmpLessDouble(_BasicOperation, opcode=_Opcode.CMP_LESS_DOUBLE, restype=_INT, argtypes=[_DOUBLE, _DOUBLE]):
    pass

class AbsDouble(_BasicOperation, opcode=_Opcode.ABS_DOUBLE, restype=_DOUBLE, argtypes=[_DOUBLE]):
    pass

class Sqrt(_BasicOperation, opcode=_Opcode.SQRT, restype=_DOUBLE, argtypes=[_DOUBLE]):
    pass

class Pow(_BasicOperation, opcode=_Opcode.POW, restype=_DOUBLE, argtypes=[_DOUBLE, _DOUBLE]):
    pass

class Exp(_BasicOperation, opcode=_Opcode.EXP, restype=_DOUBLE, argtypes=[_DOUBLE]):
    pass

class Expm1(_BasicOperation, opcode=_Opcode.EXPM1, restype=_DOUBLE, argtypes=[_DOUBLE]):
    pass

class Log(_BasicOperation, opcode=_Opcode.LOG, restype=_DOUBLE, argtypes=[_DOUBLE]):
    pass

class Log2(_BasicOperation, opcode=_Opcode.LOG2, restype=_DOUBLE, argtypes=[_DOUBLE]):
    pass

class Log10(_BasicOperation, opcode=_Opcode.LOG10, restype=_DOUBLE, argtypes=[_DOUBLE]):
    pass

class Log1p(_BasicOperation, opcode=_Opcode.LOG1P, restype=_DOUBLE, argtypes=[_DOUBLE]):
    pass

class Sin(_BasicOperation, opcode=_Opcode.SIN, restype=_DOUBLE, argtypes=[_DOUBLE]):
    pass

class Cos(_BasicOperation, opcode=_Opcode.COS, restype=_DOUBLE, argtypes=[_DOUBLE]):
    pass

class Tan(_BasicOperation, opcode=_Opcode.TAN, restype=_DOUBLE, argtypes=[_DOUBLE]):
    pass

class Asin(_BasicOperation, opcode=_Opcode.ASIN, restype=_DOUBLE, argtypes=[_DOUBLE]):
    pass

class Acos(_BasicOperation, opcode=_Opcode.ACOS, restype=_DOUBLE, argtypes=[_DOUBLE]):
    pass

class Atan(_BasicOperation, opcode=_Opcode.ATAN, restype=_DOUBLE, argtypes=[_DOUBLE]):
    pass

class Sinh(_BasicOperation, opcode=_Opcode.SINH, restype=_DOUBLE, argtypes=[_DOUBLE]):
    pass

class Cosh(_BasicOperation, opcode=_Opcode.COSH, restype=_DOUBLE, argtypes=[_DOUBLE]):
    pass

class Tanh(_BasicOperation, opcode=_Opcode.TANH, restype=_DOUBLE, argtypes=[_DOUBLE]):
    pass

class Asinh(_BasicOperation, opcode=_Opcode.ASINH, restype=_DOUBLE, argtypes=[_DOUBLE]):
    pass

class Acosh(_BasicOperation, opcode=_Opcode.ACOSH, restype=_DOUBLE, argtypes=[_DOUBLE]):
    pass

class Atanh(_BasicOperation, opcode=_Opcode.ATANH, restype=_DOUBLE, argtypes=[_DOUBLE]):
    pass

class Atan2(_BasicOperation, opcode=_Opcode.ATAN2, restype=_DOUBLE, argtypes=[_DOUBLE, _DOUBLE]):
    pass

class Random(_BasicOperation, opcode=_Opcode.RANDOM, restype=_DOUBLE, argtypes=[_INT]):
    def __init__(self, program, *arguments, **kwargs):
        assert len(arguments) == 1 and arguments[0].length == 1
        super().__init__(program, *arguments, **kwargs)

class LeastSignificantByte(_BasicOperation, opcode=_Opcode.LEAST_SIGNIFICANT_BYTE, restype=_INT, argtypes=[_INT]):
    pass

class SecondLeastSignificantByte(_BasicOperation, opcode=_Opcode.SECOND_LEAST_SIGNIFICANT_BYTE, restype=_INT, argtypes=[_INT]):
    pass

class HsvToRed(_BasicOperation, opcode=_Opcode.HSV_TO_RED, restype=_DOUBLE, argtypes=[_DOUBLE, _DOUBLE, _DOUBLE]):
    pass

class HsvToGreen(_BasicOperation, opcode=_Opcode.HSV_TO_GREEN, restype=_DOUBLE, argtypes=[_DOUBLE, _DOUBLE, _DOUBLE]):
    pass

class HsvToBlue(_BasicOperation, opcode=_Opcode.HSV_TO_BLUE, restype=_DOUBLE, argtypes=[_DOUBLE, _DOUBLE, _DOUBLE]):
    pass

class RgbToHue(_BasicOperation, opcode=_Opcode.RGB_TO_HUE, restype=_DOUBLE, argtypes=[_DOUBLE, _DOUBLE, _DOUBLE]):
    pass

class RgbToSaturation(_BasicOperation, opcode=_Opcode.RGB_TO_SATURATION, restype=_DOUBLE, argtypes=[_DOUBLE, _DOUBLE, _DOUBLE]):
    pass

class RgbToValue(_BasicOperation, opcode=_Opcode.RGB_TO_VALUE, restype=_DOUBLE, argtypes=[_DOUBLE, _DOUBLE, _DOUBLE]):
    pass

class RandomPermutation(_BasicOperation, opcode=_Opcode.RANDOM_PERMUTATION, restype=_INT, argtypes=[_INT, _INT]):
    def __init__(self, program, *arguments, **kwargs):
        assert len(arguments) == 2 and arguments[0].length == 1 and arguments[1].length == 1
        super().__init__(program, *arguments, **kwargs)