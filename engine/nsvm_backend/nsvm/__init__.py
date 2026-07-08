import ctypes
import os
import enum

from . import opcodes

class Datatype(enum.Enum):
    INT = enum.auto()
    DOUBLE = enum.auto()

INT = Datatype.INT
DOUBLE = Datatype.DOUBLE


class ActivationMode(enum.IntFlag):
    INT             = 0
    DOUBLE          = 1
    NEGATED         = 2

    ALWAYS          = 0
    EQUAL           = 4
    LESS            = 8
    LESS_EQUAL      = (EQUAL | LESS)

    NEVER           = (ALWAYS | NEGATED)
    NOT_EQUAL       = (EQUAL | NEGATED)
    GREATER_EQUAL   = (LESS | NEGATED)
    GREATER         = (LESS_EQUAL | NEGATED)

    TYPE_MASK       = 1
    RAWOP_MASK      = (8 | 4)
    OPNEG_MASK      = (8 | 4 | 2)


class _AnonUnionAux(ctypes.Union):
    _fields_ = [
        ("aux_index", ctypes.c_uint32),
        ("aux_length", ctypes.c_uint32),
    ]

class _AnonStructIndices(ctypes.Structure):
    _anonymous_ = ("aux",)
    _fields_ = [
        ("src_index2", ctypes.c_uint32),
        ("aux", _AnonUnionAux)
    ]

class _AnonUnionIndicesOrImm(ctypes.Union):
    _anonymous_ = ("indices",)
    _fields_ = [
        ("indices", _AnonStructIndices),
        ("int_imm", ctypes.c_int64),
        ("double_imm", ctypes.c_double)
    ]

class StructOperation(ctypes.Structure):
    _anonymous_ = ("aux_imm",)
    _fields_ = [
        ("opcode_and_increment", ctypes.c_uint32),
        ("length", ctypes.c_uint32),
        ("dst_index", ctypes.c_uint32),
        ("src_index1", ctypes.c_uint32),
        ("aux_imm", _AnonUnionIndicesOrImm)
    ]

class StructDirectBuffers(ctypes.Structure):
    _fields_ = [
        ("int_buffer", ctypes.POINTER(ctypes.c_int64)),
        ("double_buffer", ctypes.POINTER(ctypes.c_double))
    ]

class StructIndexedBuffers(ctypes.Structure):
    _fields_ = [
        ("int_buffer", ctypes.POINTER(ctypes.c_int64)),
        ("double_buffer", ctypes.POINTER(ctypes.c_double)),
        ("int_bases", ctypes.POINTER(ctypes.c_uint32)),
        ("double_bases", ctypes.POINTER(ctypes.c_uint32))
    ]

    def get_base(self, datatype, allocation_number):
        if datatype == Datatype.INT:
            return self.int_bases[allocation_number]
        elif datatype == Datatype.DOUBLE:
            return self.double_bases[allocation_number]
        else:
            raise RuntimeError("unknown datatype provided")

    def load_element(self, datatype, allocation_number, index):
        base = self.get_base(datatype, allocation_number)
        if datatype == Datatype.INT:
            return self.int_buffer[base+index]
        elif datatype == Datatype.DOUBLE:
            return self.double_buffer[base+index]
        else:
            raise RuntimeError("unknown datatype provided")

    def store_element(self, datatype, allocation_number, index, value):
        if datatype == Datatype.INT:
            self.int_buffer[self.int_bases[allocation_number]+index] = value
        elif datatype == Datatype.DOUBLE:
            self.double_buffer[self.double_bases[allocation_number]+index] = value
        else:
            raise RuntimeError("unknown datatype provided")

    def load_bytes(self, datatype, allocation_number, length):
        result = (ctypes.c_ubyte*length)()
        if datatype == Datatype.INT:
            c_library.load_int_bytes(ctypes.pointer(self), allocation_number, result, length)
        elif datatype == Datatype.DOUBLE:
            c_library.load_double_bytes(ctypes.pointer(self), allocation_number, result, length)
        else:
            raise RuntimeError("unknown datatype provided")
        return bytes(result)

    def store_bytes(self, datatype, allocation_number, value):
        if datatype == Datatype.INT:
            c_library.store_int_bytes(ctypes.pointer(self), allocation_number, bytes(value), len(value))
        elif datatype == Datatype.DOUBLE:
            c_library.store_double_bytes(ctypes.pointer(self), allocation_number, bytes(value), len(value))
        else:
            raise RuntimeError("unknown datatype provided")

    def copy_buffers_from(self, source, int_buffer_size, double_buffer_size):
        c_library.copy_buffers(ctypes.pointer(self), ctypes.pointer(source), int_buffer_size, double_buffer_size)

class StructActiveBuffers(ctypes.Structure):
    _fields_ = [
        ("working_buffers", ctypes.POINTER(StructDirectBuffers)),
        ("variable_buffers", ctypes.POINTER(StructIndexedBuffers)),
        ("constant_buffers", ctypes.POINTER(StructDirectBuffers)),
        ("storage_buffers", ctypes.POINTER(StructIndexedBuffers)),
        ("feedback_buffers", ctypes.POINTER(StructIndexedBuffers)),
        ("current_extent", ctypes.c_uint32)
    ]

class _ComparisonValueAux(ctypes.Union):
    _fields_ = [
        ("comparison_value_int", ctypes.c_int64),
        ("comparison_value_double", ctypes.c_double)
    ]

class StructStepInformation(ctypes.Structure):
    _anonymous_ = ("comparison_value",)
    _fields_ = [
        ("program", ctypes.POINTER(StructOperation)),
        ("program_length", ctypes.c_size_t),
        ("constant_buffers", ctypes.POINTER(StructDirectBuffers)),
        ("storage_buffers", ctypes.POINTER(StructIndexedBuffers)),
        ("feedback_buffers", ctypes.POINTER(StructIndexedBuffers)),
        ("comparison_value", _ComparisonValueAux),
        ("activation_variable_index", ctypes.c_uint32),
        ("activation_variable_offset", ctypes.c_uint32),
        ("activation_mode", ctypes.c_uint8)
    ]

class StructPipelineInformation(ctypes.Structure):
    _fields_ = [
        ("program", ctypes.POINTER(StructStepInformation)),
        ("num_steps", ctypes.c_size_t),
        ("working_buffers", ctypes.POINTER(StructDirectBuffers)),
        ("variable_buffers", ctypes.POINTER(StructIndexedBuffers))
    ]

library_path = os.path.join(os.path.dirname(__file__), "libnsvm.so")
c_library = ctypes.CDLL(library_path)

c_library.execute_program.argtypes = (ctypes.POINTER(StructActiveBuffers), ctypes.POINTER(StructOperation), ctypes.c_size_t)
c_library.execute_program.restype = None

c_library.execute_step.argtypes = (
    ctypes.POINTER(StructDirectBuffers),
    ctypes.POINTER(StructIndexedBuffers),
    ctypes.POINTER(StructStepInformation)
)
c_library.execute_step.restype = None

c_library.execute_pipeline.argtypes = (
    ctypes.POINTER(StructPipelineInformation),
)
c_library.execute_pipeline.restype = None

c_library.generate_random_sequence.argtypes = (ctypes.c_int64, ctypes.POINTER(ctypes.c_double), ctypes.c_size_t)
c_library.generate_random_sequence.restype = None

c_library.generate_random_permutation.argtypes = (ctypes.c_int64, ctypes.POINTER(ctypes.c_int64), ctypes.c_size_t, ctypes.c_int64)
c_library.generate_random_permutation.restype = None

c_library.compare_int_arrays.argtypes = (
    ctypes.POINTER(StructIndexedBuffers),
    ctypes.POINTER(StructIndexedBuffers),
    ctypes.c_uint32,
    ctypes.c_uint32,
    ctypes.c_uint32
)
c_library.compare_int_arrays.restype = ctypes.c_bool

c_library.compare_double_arrays.argtypes = (
    ctypes.POINTER(StructIndexedBuffers),
    ctypes.POINTER(StructIndexedBuffers),
    ctypes.c_uint32,
    ctypes.c_uint32,
    ctypes.c_uint32
)
c_library.compare_double_arrays.restype = ctypes.c_bool

c_library.load_int_bytes.argtypes = (
    ctypes.POINTER(StructIndexedBuffers),
    ctypes.c_uint32,
    ctypes.POINTER(ctypes.c_ubyte),
    ctypes.c_uint32
)
c_library.load_int_bytes.restype = None

c_library.load_double_bytes.argtypes = (
    ctypes.POINTER(StructIndexedBuffers),
    ctypes.c_uint32,
    ctypes.POINTER(ctypes.c_ubyte),
    ctypes.c_uint32
)
c_library.load_double_bytes.restype = None

c_library.store_int_bytes.argtypes = (
    ctypes.POINTER(StructIndexedBuffers),
    ctypes.c_uint32,
    ctypes.c_char_p,
    ctypes.c_uint32
)
c_library.store_int_bytes.restype = None

c_library.store_double_bytes.argtypes = (
    ctypes.POINTER(StructIndexedBuffers),
    ctypes.c_uint32,
    ctypes.c_char_p,
    ctypes.c_uint32
)
c_library.store_double_bytes.restype = None

c_library.copy_buffers.argtypes = (
    ctypes.POINTER(StructIndexedBuffers),
    ctypes.POINTER(StructIndexedBuffers),
    ctypes.c_uint32,
    ctypes.c_uint32
)
c_library.copy_buffers.restype = None


def execute_program(assembled_program, active_buffers):
    ops = assembled_program.operation_structs
    c_library.execute_program(ctypes.pointer(active_buffers), ops, len(ops))

def execute_step(step_information, working_buffers, variable_buffers):
    c_library.execute_step(working_buffers, variable_buffers, step_information)

def execute_pipeline(pipeline_information):
    c_library.execute_pipeline(ctypes.pointer(pipeline_information))

def compare_arrays(datatype, first, second, first_allocation_number, second_allocation_number, length):
    if datatype == Datatype.INT:
        return c_library.compare_int_arrays(
            ctypes.pointer(first),
            ctypes.pointer(second),
            first_allocation_number,
            second_allocation_number,
            length
        )
    elif datatype == Datatype.DOUBLE:
        return c_library.compare_double_arrays(
            ctypes.pointer(first),
            ctypes.pointer(second),
            first_allocation_number,
            second_allocation_number,
            length
        )
    else:
        raise RuntimeError("unknown datatype provided")
