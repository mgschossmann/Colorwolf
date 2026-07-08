from collections import defaultdict
import ctypes

from . import operations
from .allocation import Allocation
from .live_values import ConstantValue
from .nsvm import Datatype, StructDirectBuffers

from .assembled_program import AssembledProgram

# Parts of this file were generated from opcodes.py using the following script
# invocation: ./convert.py <path to opcodes.py>

"""
#!/usr/bin/env python3

import sys

def snake2camel(s):
    components = s.split("_")
    return "".join([c.lower() for c in components[:1]] + [c.lower().capitalize() for c in components[1:]])

def snake2Pascal(s):
    components = s.split("_")
    return "".join([c.lower().capitalize() for c in components])

opcodes = [l.strip().split("=")[0].strip() for l in open(sys.argv[1], "r").readlines()[3:]]

for opcode in opcodes:
    print(f"def {snake2camel(opcode)}(self, *args, **kwargs):")
    print(f"    op = operations.{snake2Pascal(opcode)}(self, *args, **kwargs)")
    print(f"    op.position = len(self.operations)")
    print(f"    self.operations.append(op)")
    print(f"    return op.result")
    print()
"""

class Program:
    def __init__(self):
        self.operations = []

        self.cache = {}     # can be used to store values / bundles that are only valid for this program
        self.const_cache = {}

        self.vbundles = {} # Variable -> (root) vbundle
        self.sbundles = {} # NodeStateInstance -> sbundle
        self.fbundles = {} # NodeFeedbackInstance -> sbundle


        self.working_values = set()
        self.variable_values = set()
        self.constant_values = set()
        self.storage_values = set()
        self.feedback_values = set()

        self.int_constants = []
        self.double_constants = []

        self.int_working_buffer_length = None
        self.double_working_buffer_length = None

    def __repr__(self):
        result = ""
        for op in self.operations:
            result += repr(op) + "\n"

        if self.int_working_buffer_length is not None:
            result += "\n"
            result += f"len(ints) = {self.int_working_buffer_length}\n"
            result += f"len(doubles) = {self.double_working_buffer_length}\n"
            result += "\n"

            for working_value in sorted(self.working_values, key=lambda v:v.producer.position):
                result += f"{working_value}: {super(type(working_value), working_value).__repr__()}\n"

        return result

    def set_hidden_time_variable(self, hidden_time_variable):
        self.hidden_time_variable = hidden_time_variable

    def set_hidden_ticknumber_variable(self, hidden_ticknumber_variable):
        self.hidden_ticknumber_variable = hidden_ticknumber_variable

    def set_hidden_event_indicator_variable(self, hidden_event_indicator_variable):
        self.hidden_event_indicator_variable = hidden_event_indicator_variable

    def set_hidden_global_reset_event_variable(self, hidden_global_reset_event_variable):
        self.hidden_global_reset_event_variable = hidden_global_reset_event_variable

    def assemble(self):
        return AssembledProgram(self)

    
    def derive_vbundles(self, variables):
        self.vbundles = {variable: variable.abstract_vbundle.derive_for(self) for variable in variables}

    def derive_sbundles(self, state_instances):
        self.sbundles = {state_instance: state_instance.abstract_sbundle.derive_for(self) for state_instance in state_instances}

    def derive_fbundles(self, feedback_instances):
        self.fbundles = {feedback_instance: feedback_instance.abstract_fbundle.derive_for(self) for feedback_instance in feedback_instances}


    def register_working_value(self, value):
        self.working_values.add(value)

    def register_variable_value(self, value):
        self.variable_values.add(value)

    def register_constant_value(self, value):
        self.constant_values.add(value)

    def register_storage_value(self, value):
        self.storage_values.add(value)

    def register_feedback_value(self, value):
        self.feedback_values.add(value)

    def _remove_hazards_for_values(self, values):
        by_allocation_number = defaultdict(set)

        for value in values:
            assert value.allocation_number is not None
            by_allocation_number[value.allocation_number].add(value)

        for values in by_allocation_number.values():
            writers = set.union(*[value.writers for value in values])
            readers = set.union(*[value.readers for value in values])

            max_reader_position = max((reader.position for reader in readers), default=0)

            for writer in writers:
                if writer.position <= max_reader_position:
                    old_position = writer.position
                    self.operations.pop(writer.position)
                    self.operations.insert(max_reader_position, writer)
                    for i in range(old_position, max_reader_position):  # update positions where they changed
                        self.operations[i].position = i
                    max_reader_position -= 1

    def remove_hazards(self):
        """
            The semantics of the nodesystem specify that reading from
            a variable always yields the value it contained *before*
            graph execution. Any writes to any location in the variable
            (and also storage-) buffers must therefore happen after
            all reads to the same location.

            The code that converts the graph into nsvm instructions does
            not follow this rule. Therefore, some write accesses might 
            have to be moved.
        """

        self._remove_hazards_for_values(self.variable_values)
        self._remove_hazards_for_values(self.storage_values)

    def insert_extents(self):
        new_operations = []
        current_extent = None

        for operation in self.operations:
            if operation.required_extent is not None:
                if operation.required_extent != current_extent:
                    current_extent = operation.required_extent
                    op = operations.SetExtent(self, current_extent)
                    op.position = len(new_operations)
                    new_operations.append(op)

            operation.position = len(new_operations)
            new_operations.append(operation)

        self.operations = new_operations


    def _allocate_working_values_for_datatype(self, datatype):
        """
            We generate a far from ideal allocation, as memory is less a constraint than time.
            As usually many blocks of the same size are needed, there are no consolidations. 
        """

        claims = [set() for _ in range(len(self.operations))]
        releases = [set() for _ in range(len(self.operations))]

        for working_value in self.working_values:
            if working_value.nsvm_datatype == datatype:
                max_reader_position = max((reader.position for reader in working_value.readers), default=0)
                max_reader_position = max(working_value.producer.position, max_reader_position)
                claims[working_value.producer.position].add(working_value)
                releases[max_reader_position].add(working_value)


        current_size = 0
        free_allocations = defaultdict(list)    # size -> stack of blocks

        for i in range(len(self.operations)):
            for value in claims[i]:
                if len(free_allocations[value.length]):
                    value.allocation = free_allocations[value.length].pop()
                else:
                    new_allocation = Allocation(datatype, current_size, value.length)
                    current_size += value.length
                    value.allocation = new_allocation

            for value in releases[i]:
                free_allocations[value.length].append(value.allocation)

        return current_size

    def allocate_working_values(self):
        self.int_working_buffer_length = self._allocate_working_values_for_datatype(Datatype.INT)
        self.double_working_buffer_length = self._allocate_working_values_for_datatype(Datatype.DOUBLE)

    def allocate_constant_values(self):
        int_buffer_c = (ctypes.c_int64 * len(self.int_constants))(*self.int_constants)
        double_buffer_c = (ctypes.c_double * len(self.double_constants))(*self.double_constants)
        return StructDirectBuffers(int_buffer_c, double_buffer_c)

    ########################## convenience functions ##########################

    def load_int_constant(self, value):
        return self.load_single_constant(Datatype.INT, value)

    def load_double_constant(self, value):
        return self.load_single_constant(Datatype.DOUBLE, value)

    def load_single_constant(self, datatype, value):
        key = (datatype, value)
        if key in self.const_cache:
            return self.const_cache[key]

        if datatype == Datatype.INT:
            wvalue = self.singleIntConstant(value)
        elif datatype == Datatype.DOUBLE:
            wvalue = self.singleDoubleConstant(value)
        else:
            raise RuntimeError("unknown datatype provided")

        self.const_cache[key] = wvalue
        return wvalue

    def load_constant_array(self, datatype, array):
        key = (datatype, *array)
        if key in self.const_cache:
            return self.const_cache[key]

        if datatype == Datatype.INT:
            allocation = Allocation(Datatype.INT, len(self.int_constants), len(array))
            self.int_constants.extend(array)
            value = ConstantValue(self, Datatype.INT, len(array))
            value.allocation = allocation
            return self.readIntConstant(value)
        elif datatype == Datatype.DOUBLE:
            allocation = Allocation(Datatype.DOUBLE, len(self.double_constants), len(array))
            self.double_constants.extend(array)
            value = ConstantValue(self, Datatype.DOUBLE, len(array))
            value.allocation = allocation
            return self.readDoubleConstant(value)
        else:
            raise RuntimeError("unknown datatype provided")

    def read_from_vvalue(self, datatype, vvalue):
        if datatype == Datatype.INT:
            return self.readIntVariable(vvalue)
        elif datatype == Datatype.DOUBLE:
            return self.readDoubleVariable(vvalue)
        else:
            raise RuntimeError("unknown datatype provided")

    def read_elements_from_vvalue(self, datatype, vvalue, indices_wvalue, fallback_wvalue):
        if datatype == Datatype.INT:
            return self.readIntVariableElement(vvalue, indices_wvalue, fallback_wvalue)
        elif datatype == Datatype.DOUBLE:
            return self.readDoubleVariableElement(vvalue, indices_wvalue, fallback_wvalue)
        else:
            raise RuntimeError("unknown datatype provided")

    def write_to_vvalue(self, datatype, vvalue, wvalue):
        if datatype == Datatype.INT:
            return self.writeIntVariable(vvalue, wvalue)
        elif datatype == Datatype.DOUBLE:
            return self.writeDoubleVariable(vvalue, wvalue)
        else:
            raise RuntimeError("unknown datatype provided")

    def write_elements_to_vvalue(self, datatype, vvalue, indices_wvalue, values_wvalue):
        if datatype == Datatype.INT:
            return self.writeIntVariableElement(vvalue, indices_wvalue, values_wvalue)
        elif datatype == Datatype.DOUBLE:
            return self.writeDoubleVariableElement(vvalue, indices_wvalue, values_wvalue)
        else:
            raise RuntimeError("unknown datatype provided")

    def read_elements_from_array(self, datatype, array_wvalue, indices_wvalue, fallback_wvalue):
        if datatype == Datatype.INT:
            return self.readIntArrayElement(array_wvalue, indices_wvalue, fallback_wvalue)
        elif datatype == Datatype.DOUBLE:
            return self.readDoubleArrayElement(array_wvalue, indices_wvalue, fallback_wvalue)
        else:
            raise RuntimeError("unknown datatype provided")

    def replace_elements_in_array(self, datatype, array_wvalue, indices_wvalue, values_wvalue):
        if datatype == Datatype.INT:
            return self.replaceIntArrayElement(array_wvalue, indices_wvalue, values_wvalue)
        elif datatype == Datatype.DOUBLE:
            return self.replaceDoubleArrayElement(array_wvalue, indices_wvalue, values_wvalue)
        else:
            raise RuntimeError("unknown datatype provided")

    def choose_int(self, condition, if_true, if_false):
        return self.chooseInt(if_true, if_false, condition)

    def choose_double(self, condition, if_true, if_false):
        return self.chooseDouble(if_true, if_false, condition)

    def choose_wvalue(self, datatype, condition, if_true, if_false):
        if datatype == Datatype.INT:
            return self.chooseInt(if_true, if_false, condition)
        elif datatype == Datatype.DOUBLE:
            return self.chooseDouble(if_true, if_false, condition)
        else:
            raise RuntimeError("unknown datatype provided")


    def read_from_svalue(self, datatype, svalue):
        if datatype == Datatype.INT:
            return self.readIntStorage(svalue)
        elif datatype == Datatype.DOUBLE:
            return self.readDoubleStorage(svalue)
        else:
            raise RuntimeError("unknown datatype provided")

    def write_to_svalue(self, datatype, svalue, wvalue):
        if datatype == Datatype.INT:
            return self.writeIntStorage(svalue, wvalue)
        elif datatype == Datatype.DOUBLE:
            return self.writeDoubleStorage(svalue, wvalue)
        else:
            raise RuntimeError("unknown datatype provided")


    def read_from_fvalue(self, datatype, fvalue):
        if datatype == Datatype.INT:
            return self.readIntFeedback(fvalue)
        elif datatype == Datatype.DOUBLE:
            return self.readDoubleFeedback(fvalue)
        else:
            raise RuntimeError("unknown datatype provided")

    def write_to_fvalue(self, datatype, fvalue, wvalue):
        if datatype == Datatype.INT:
            return self.writeIntFeedback(fvalue, wvalue)
        elif datatype == Datatype.DOUBLE:
            return self.writeDoubleFeedback(fvalue, wvalue)
        else:
            raise RuntimeError("unknown datatype provided")


    def concatenate_wvalues(self, datatype, wvalue1, wvalue2, **kwargs):
        if datatype == Datatype.INT:
            return self.concatenateInt(wvalue1, wvalue2, **kwargs)
        elif datatype == Datatype.DOUBLE:
            return self.concatenateDouble(wvalue1, wvalue2, **kwargs)
        else:
            raise RuntimeError("unknown datatype provided")

    def reverse_wvalue(self, datatype, wvalue):
        if datatype == Datatype.INT:
            return self.reverseInt(wvalue)
        elif datatype == Datatype.DOUBLE:
            return self.reverseDouble(wvalue)
        else:
            raise RuntimeError("unknown datatype provided")


    def add_wvalues(self, datatype, wvalue1, wvalue2):
        if datatype == Datatype.INT:
            return self.addInt(wvalue1, wvalue2)
        elif datatype == Datatype.DOUBLE:
            return self.addDouble(wvalue1, wvalue2)
        else:
            raise RuntimeError("unknown datatype provided")

    def sub_wvalues(self, datatype, wvalue1, wvalue2):
        if datatype == Datatype.INT:
            return self.subInt(wvalue1, wvalue2)
        elif datatype == Datatype.DOUBLE:
            return self.subDouble(wvalue1, wvalue2)
        else:
            raise RuntimeError("unknown datatype provided")

    def mul_wvalues(self, datatype, wvalue1, wvalue2):
        if datatype == Datatype.INT:
            return self.mulInt(wvalue1, wvalue2)
        elif datatype == Datatype.DOUBLE:
            return self.mulDouble(wvalue1, wvalue2)
        else:
            raise RuntimeError("unknown datatype provided")

    def cmp_less_wvalues(self, datatype, wvalue1, wvalue2):
        if datatype == Datatype.INT:
            return self.cmpLessInt(wvalue1, wvalue2)
        elif datatype == Datatype.DOUBLE:
            return self.cmpLessDouble(wvalue1, wvalue2)
        else:
            raise RuntimeError("unknown datatype provided")

    def cmp_less_equal_wvalues(self, datatype, wvalue1, wvalue2):
        if datatype == Datatype.INT:
            return self.cmpLessEqualInt(wvalue1, wvalue2)
        elif datatype == Datatype.DOUBLE:
            return self.cmpLessEqualDouble(wvalue1, wvalue2)
        else:
            raise RuntimeError("unknown datatype provided")

    def cmp_equal_wvalues(self, datatype, wvalue1, wvalue2):
        if datatype == Datatype.INT:
            return self.cmpEqualInt(wvalue1, wvalue2)
        elif datatype == Datatype.DOUBLE:
            return self.cmpEqualDouble(wvalue1, wvalue2)
        else:
            raise RuntimeError("unknown datatype provided")

    ################################ generated ################################

    def setExtent(self, *args, **kwargs):
        op = operations.SetExtent(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def copyInt(self, *args, **kwargs):
        op = operations.CopyInt(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def copyDouble(self, *args, **kwargs):
        op = operations.CopyDouble(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def singleIntConstant(self, *args, **kwargs):
        op = operations.SingleIntConstant(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def singleDoubleConstant(self, *args, **kwargs):
        op = operations.SingleDoubleConstant(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def readIntVariable(self, *args, **kwargs):
        op = operations.ReadIntVariable(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def readDoubleVariable(self, *args, **kwargs):
        op = operations.ReadDoubleVariable(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def writeIntVariable(self, *args, **kwargs):
        op = operations.WriteIntVariable(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def writeDoubleVariable(self, *args, **kwargs):
        op = operations.WriteDoubleVariable(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def readIntVariableElement(self, *args, **kwargs):
        op = operations.ReadIntVariableElement(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def readDoubleVariableElement(self, *args, **kwargs):
        op = operations.ReadDoubleVariableElement(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def writeIntVariableElement(self, *args, **kwargs):
        op = operations.WriteIntVariableElement(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def writeDoubleVariableElement(self, *args, **kwargs):
        op = operations.WriteDoubleVariableElement(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def readIntArrayElement(self, *args, **kwargs):
        op = operations.ReadIntArrayElement(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def readDoubleArrayElement(self, *args, **kwargs):
        op = operations.ReadDoubleArrayElement(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def replaceIntArrayElement(self, *args, **kwargs):
        op = operations.ReplaceIntArrayElement(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def replaceDoubleArrayElement(self, *args, **kwargs):
        op = operations.ReplaceDoubleArrayElement(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def readIntStorage(self, *args, **kwargs):
        op = operations.ReadIntStorage(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def readDoubleStorage(self, *args, **kwargs):
        op = operations.ReadDoubleStorage(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def writeIntStorage(self, *args, **kwargs):
        op = operations.WriteIntStorage(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def writeDoubleStorage(self, *args, **kwargs):
        op = operations.WriteDoubleStorage(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def readIntConstant(self, *args, **kwargs):
        op = operations.ReadIntConstant(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def readDoubleConstant(self, *args, **kwargs):
        op = operations.ReadDoubleConstant(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def writeIntFeedback(self, *args, **kwargs):
        op = operations.WriteIntFeedback(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def writeDoubleFeedback(self, *args, **kwargs):
        op = operations.WriteDoubleFeedback(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def concatenateInt(self, *args, **kwargs):
        op = operations.ConcatenateInt(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def concatenateDouble(self, *args, **kwargs):
        op = operations.ConcatenateDouble(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def repeatInt(self, *args, **kwargs):
        op = operations.RepeatInt(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def repeatDouble(self, *args, **kwargs):
        op = operations.RepeatDouble(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def repeatSingleInt(self, *args, **kwargs):
        op = operations.RepeatSingleInt(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def repeatSingleDouble(self, *args, **kwargs):
        op = operations.RepeatSingleDouble(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def reverseInt(self, *args, **kwargs):
        op = operations.ReverseInt(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def reverseDouble(self, *args, **kwargs):
        op = operations.ReverseDouble(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def chooseInt(self, *args, **kwargs):
        op = operations.ChooseInt(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def chooseDouble(self, *args, **kwargs):
        op = operations.ChooseDouble(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def addInt(self, *args, **kwargs):
        op = operations.AddInt(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def addDouble(self, *args, **kwargs):
        op = operations.AddDouble(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def subInt(self, *args, **kwargs):
        op = operations.SubInt(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def subDouble(self, *args, **kwargs):
        op = operations.SubDouble(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def mulInt(self, *args, **kwargs):
        op = operations.MulInt(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def mulDouble(self, *args, **kwargs):
        op = operations.MulDouble(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def divInt(self, *args, **kwargs):
        op = operations.DivInt(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def divDouble(self, *args, **kwargs):
        op = operations.DivDouble(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def modInt(self, *args, **kwargs):
        op = operations.ModInt(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def modDouble(self, *args, **kwargs):
        op = operations.ModDouble(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def minInt(self, *args, **kwargs):
        op = operations.MinInt(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def minDouble(self, *args, **kwargs):
        op = operations.MinDouble(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def maxInt(self, *args, **kwargs):
        op = operations.MaxInt(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def maxDouble(self, *args, **kwargs):
        op = operations.MaxDouble(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def cmpEqualInt(self, *args, **kwargs):
        op = operations.CmpEqualInt(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def cmpEqualDouble(self, *args, **kwargs):
        op = operations.CmpEqualDouble(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def cmpLessEqualInt(self, *args, **kwargs):
        op = operations.CmpLessEqualInt(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def cmpLessEqualDouble(self, *args, **kwargs):
        op = operations.CmpLessEqualDouble(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def cmpLessInt(self, *args, **kwargs):
        op = operations.CmpLessInt(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def cmpLessDouble(self, *args, **kwargs):
        op = operations.CmpLessDouble(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def absInt(self, *args, **kwargs):
        op = operations.AbsInt(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def absDouble(self, *args, **kwargs):
        op = operations.AbsDouble(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def boolAnd(self, *args, **kwargs):
        op = operations.BoolAnd(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def boolNand(self, *args, **kwargs):
        op = operations.BoolNand(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def boolOr(self, *args, **kwargs):
        op = operations.BoolOr(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def boolNor(self, *args, **kwargs):
        op = operations.BoolNor(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def boolXor(self, *args, **kwargs):
        op = operations.BoolXor(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def boolNot(self, *args, **kwargs):
        op = operations.BoolNot(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def round(self, *args, **kwargs):
        op = operations.Round(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def roundeven(self, *args, **kwargs):
        op = operations.Roundeven(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def intToDouble(self, *args, **kwargs):
        op = operations.IntToDouble(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def floor(self, *args, **kwargs):
        op = operations.Floor(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def ceil(self, *args, **kwargs):
        op = operations.Ceil(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def truncate(self, *args, **kwargs):
        op = operations.Truncate(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def sqrt(self, *args, **kwargs):
        op = operations.Sqrt(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def pow(self, *args, **kwargs):
        op = operations.Pow(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def exp(self, *args, **kwargs):
        op = operations.Exp(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def expm1(self, *args, **kwargs):
        op = operations.Expm1(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def log(self, *args, **kwargs):
        op = operations.Log(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def log2(self, *args, **kwargs):
        op = operations.Log2(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def log10(self, *args, **kwargs):
        op = operations.Log10(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def log1p(self, *args, **kwargs):
        op = operations.Log1p(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def sin(self, *args, **kwargs):
        op = operations.Sin(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def cos(self, *args, **kwargs):
        op = operations.Cos(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def tan(self, *args, **kwargs):
        op = operations.Tan(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def asin(self, *args, **kwargs):
        op = operations.Asin(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def acos(self, *args, **kwargs):
        op = operations.Acos(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def atan(self, *args, **kwargs):
        op = operations.Atan(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def sinh(self, *args, **kwargs):
        op = operations.Sinh(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def cosh(self, *args, **kwargs):
        op = operations.Cosh(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def tanh(self, *args, **kwargs):
        op = operations.Tanh(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def asinh(self, *args, **kwargs):
        op = operations.Asinh(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def acosh(self, *args, **kwargs):
        op = operations.Acosh(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def atanh(self, *args, **kwargs):
        op = operations.Atanh(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def atan2(self, *args, **kwargs):
        op = operations.Atan2(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def random(self, *args, **kwargs):
        op = operations.Random(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def leastSignificantByte(self, *args, **kwargs):
        op = operations.LeastSignificantByte(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def secondLeastSignificantByte(self, *args, **kwargs):
        op = operations.SecondLeastSignificantByte(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def hsvToRed(self, *args, **kwargs):
        op = operations.HsvToRed(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def hsvToGreen(self, *args, **kwargs):
        op = operations.HsvToGreen(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def hsvToBlue(self, *args, **kwargs):
        op = operations.HsvToBlue(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def rgbToHue(self, *args, **kwargs):
        op = operations.RgbToHue(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def rgbToSaturation(self, *args, **kwargs):
        op = operations.RgbToSaturation(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def rgbToValue(self, *args, **kwargs):
        op = operations.RgbToValue(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result

    def randomPermutation(self, *args, **kwargs):
        op = operations.RandomPermutation(self, *args, **kwargs)
        op.position = len(self.operations)
        self.operations.append(op)
        return op.result
