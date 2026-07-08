from engine import values
from common import mutable
from engine.base_node import BaseNode
from common import model


class InputNode(model.nodes.InputNode, BaseNode):
    def get_variable(self, instance):
        variable_reference = instance.inputs[0].get_value(0)
        if not values.VariableReference.can_cast_from(variable_reference.__class__):
            return None
        return values.VariableReference.cast_function_from(variable_reference.__class__)(variable_reference).value

    def multi_instance_function(self, instance, context):
        variable = self.get_variable(instance)
        if variable is None:
            out = values.Empty()
            instance.outputs[0].set_value(0, out)
        else:
            for i in range(variable.length):
                instance.outputs[0].set_value(i, variable.values[i].clone())

    def multi_instance_const_function(self, instance, context):
        pass

    def collect_operations_for_instance(self, prog, instance):
        variable = self.get_variable(instance)
        if variable is None:
            out = values.Empty.wbundle()
        else:
            out = variable.nsvm_read(prog)
        instance.outputs[0].set_nsvm_bundle(prog, out)

    def deduce_datatypes(self, instance, input_datatypes):
        if len(input_datatypes) != 1:
            raise ValueError("InputNode.deduce_datatypes expects len(input_datatypes) = 1")

        if not values.VariableReference.can_cast_from(input_datatypes[0]):
            return None

        variable = self.get_variable(instance)
        if variable is None:
            datatype = values.Empty
        else:
            datatype = variable.datatype
        
        return [datatype]

    def set_datatypes(self, instance, input_datatypes, output_datatypes):
        output_datatype = self.deduce_datatypes(instance, input_datatypes)[0]
        instance.outputs[0].set_datatype(output_datatype)


    def deduce_multiplicities(self, instance, input_multiplicities):
        if len(input_multiplicities) != 1:
            raise ValueError("InputNode.deduce_multiplicities expects len(input_multiplicities) = 1")

        if input_multiplicities[0] != 1:
            return None

        variable = self.get_variable(instance)
        if variable is None:
            multiplicity = 1
        else:
            multiplicity = variable.length
        
        return [multiplicity]

    def set_multiplicities(self, instance, input_multiplicities, output_multiplicities):
        multiplicity = output_multiplicities[0]
        instance.outputs[0].set_multiplicity(multiplicity)


    def deduce_constnesses(self, instance, input_constnesses):
        result = super().deduce_constnesses(instance, input_constnesses)
        if result is None:
            return None
        return [False]


class OutputNode(model.nodes.OutputNode, BaseNode):
    def get_variable(self, instance):
        variable_reference = instance.inputs[0].get_value(0)
        if not values.VariableReference.can_cast_from(variable_reference.__class__):
            return None
        return values.VariableReference.cast_function_from(variable_reference.__class__)(variable_reference).value

    def multi_instance_function(self, instance, context):
        variable = self.get_variable(instance)
        if variable is not None:
            if instance.input_multiplicity == 1:
                input_value = instance.inputs[1].get_value(0)
                for i in range(variable.length):
                    variable.next_values[i] = input_value.clone()
            else:
                for i in range(variable.length):
                    variable.next_values[i] = instance.inputs[1].get_value(i).clone()

    def multi_instance_const_function(self, instance, context):
        pass

    def instance_provides_operations(self, prog, instance):
        return True

    def collect_operations_for_instance(self, prog, instance):
        variable = self.get_variable(instance)
        input_bundle = instance.inputs[1].get_nsvm_bundle(prog)

        if variable is not None:
            variable.nsvm_write(prog, input_bundle)


    def deduce_datatypes(self, instance, input_datatypes):
        if len(input_datatypes) != 2:
            raise ValueError("OutputNode.deduce_datatypes expects len(input_datatypes) = 2")

        if not values.VariableReference.can_cast_from(input_datatypes[0]):
            return None

        variable = self.get_variable(instance)
        if variable is None:
            return [] # accept every input

        datatype = variable.datatype

        if datatype.can_cast_from(input_datatypes[1]):
            return []

        return None

    def set_datatypes(self, instance, input_datatypes, output_datatypes):
        variable = self.get_variable(instance)
        if variable is None:
            instance.inputs[1].unset_cast_function()
            return

        datatype = variable.datatype

        instance.inputs[1].set_cast_function(datatype, input_datatypes[1])
        
        return

    def deduce_multiplicities(self, instance, input_multiplicities):
        if len(input_multiplicities) != 2:
            raise ValueError("OutputNode.deduce_multiplicities expects len(input_multiplicities) = 2")

        if input_multiplicities[0] != 1:
            return None

        variable = self.get_variable(instance)
        if variable is None:
            multiplicity = 1
        else:
            multiplicity = variable.length

        instance.input_multiplicity = 0

        if input_multiplicities[1] == 1 or input_multiplicities[1] == multiplicity:
            instance.input_multiplicity = input_multiplicities[1]
            return []

        return None

    def set_multiplicities(self, instance, input_multiplicities, output_multiplicities):
        pass

    def get_modified_variables(self, instance, context):
        variable = self.get_variable(instance)
        if variable is None:
            return []
        return [(variable, range(variable.length))]


class IndexedInputNode(model.nodes.IndexedInputNode, BaseNode):
    def get_variable(self, instance):
        variable_reference = instance.inputs[0].get_value(0)
        if not values.VariableReference.can_cast_from(variable_reference.__class__):
            return None
        return values.VariableReference.cast_function_from(variable_reference.__class__)(variable_reference).value

    def function(self, instance, fn_context):
        variable = self.get_variable(instance)
        index = instance.get_input(1, fn_context).value
        if variable is None or index not in range(len(variable.values)):
            out = instance.get_input(2, fn_context).clone()
        else:
            out = self._casted(variable.values[index])
        instance.set_output(0, fn_context, out)

    def multi_instance_const_function(self, instance, context):
        pass

    def collect_operations_for_instance(self, prog, instance):
        variable = self.get_variable(instance)
        indices = instance.inputs[1].get_nsvm_bundle(prog).value
        fallback_values = instance.inputs[2].get_nsvm_bundle(prog)
        if variable is None:
            out = fallback_values
        else:
            out = variable.nsvm_read_elements(prog, indices, fallback_values)
        instance.outputs[0].set_nsvm_bundle(prog, out)

    def deduce_datatypes(self, instance, input_datatypes):
        if len(input_datatypes) != 3:
            raise ValueError("IndexedInputNode.deduce_datatypes expects len(input_datatypes) = 3")

        if not values.VariableReference.can_cast_from(input_datatypes[0]):
            return None

        if not values.Integer.can_cast_from(input_datatypes[1]):
            return None

        variable = self.get_variable(instance)

        if variable is None:
            datatype = input_datatypes[2]
            return [datatype]
        
        supported_types = values.all_in_casting_preference_order

        for output_datatype in supported_types:
            if output_datatype.can_cast_from(variable.datatype) and output_datatype.can_cast_from(input_datatypes[2]):
                return [output_datatype]

    def set_datatypes(self, instance, input_datatypes, output_datatypes):
        output_datatype = self.deduce_datatypes(instance, input_datatypes)[0]
        instance.outputs[0].set_datatype(output_datatype)

        variable = self.get_variable(instance)
        if variable is None:
            instance.inputs[1].unset_cast_function()
            instance.inputs[2].unset_cast_function()
            self.unset_cast_function()
            return

        instance.inputs[1].set_cast_function(values.Integer, input_datatypes[1])
        instance.inputs[2].set_cast_function(output_datatype, input_datatypes[2])
        self.set_cast_function(output_datatype, variable.datatype)

    def deduce_constnesses(self, instance, input_constnesses):
        if len(input_constnesses) != 3:
            raise ValueError("IndexedInputNode.deduce_constnesses expects len(input_constnesses) = 3")
        return [False]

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


class IndexedOutputNode(model.nodes.IndexedOutputNode, BaseNode):
    def get_variable(self, instance):
        variable_reference = instance.inputs[0].get_value(0)
        if not values.VariableReference.can_cast_from(variable_reference.__class__):
            return None
        return values.VariableReference.cast_function_from(variable_reference.__class__)(variable_reference).value

    # writes into nowhere get ignored
    # if there are multiple writes to the same index, the last write will override the others
    def function(self, instance, fn_context):
        variable = self.get_variable(instance)
        index = instance.get_input(1, fn_context).value
        value = instance.get_input(2, fn_context)
        if variable is not None:
            if index in range(len(variable.next_values)):
                variable.next_values[index] = value.clone()

    def multi_instance_const_function(self, instance, context):
        pass

    def collect_operations_for_instance(self, prog, instance):
        variable = self.get_variable(instance)
        indices = instance.inputs[1].get_nsvm_bundle(prog).value
        new_values = instance.inputs[2].get_nsvm_bundle(prog)
        if variable is not None:
            variable.nsvm_write_elements(prog, indices, new_values)

    def deduce_datatypes(self, instance, input_datatypes):
        if len(input_datatypes) != 3:
            raise ValueError("IndexedOutputNode.deduce_datatypes expects len(input_datatypes) = 3")

        if not values.VariableReference.can_cast_from(input_datatypes[0]):
            return None

        if not values.Integer.can_cast_from(input_datatypes[1]):
            return None

        variable = self.get_variable(instance)
        if variable is None:
            return [] # accept every input
        else:
            datatype = variable.datatype

        if not datatype.can_cast_from(input_datatypes[2]):
            return None
        
        return []

    def set_datatypes(self, instance, input_datatypes, output_datatypes):
        variable = self.get_variable(instance)
        if variable is None:
            instance.inputs[1].unset_cast_function()
            instance.inputs[2].unset_cast_function()
            return

        datatype = variable.datatype

        instance.inputs[1].set_cast_function(values.Integer, input_datatypes[1])
        instance.inputs[2].set_cast_function(datatype, input_datatypes[2])


    def deduce_constnesses(self, instance, input_constnesses):
        if len(input_constnesses) != 3:
            raise ValueError("IndexedOutputNode.deduce_constnesses expects len(input_constnesses) = 3")
        instance._has_constant_indices = input_constnesses[1]
        return []

    def set_constnesses(self, instance, input_constnesses, output_constnesses):
        instance._execute_in_const_function = False

    def get_modified_variables(self, instance, context):
        variable = self.get_variable(instance)
        if variable is None:
            return []
        if instance._has_constant_indices:
            num_indices = instance.inputs[1].get_multiplicity()
            indices = [instance.inputs[1].get_value(i).value for i in range(num_indices)]
            indices = [i for i in indices if i in range(variable.length)]
            return [(variable, indices)]
        else:
            return [(variable, range(variable.length))]


class VariableLengthNode(model.nodes.VariableLengthNode, BaseNode):
    def get_variable(self, instance):
        variable_reference = instance.inputs[0].get_value(0)
        if not values.VariableReference.can_cast_from(variable_reference.__class__):
            return None
        return values.VariableReference.cast_function_from(variable_reference.__class__)(variable_reference).value

    def multi_instance_const_function(self, instance, context):
        variable = self.get_variable(instance)
        if variable is None:
            length = 1
        else:
            length = variable.length

        instance.outputs[0].set_value(0, values.Integer(length))

    def collect_operations_for_instance(self, prog, instance):
        pass    # always const

    def deduce_multiplicities(self, instance, input_multiplicities):
        if len(input_multiplicities) != 1:
            raise ValueError("VariableLengthNode.deduce_multiplicities expects len(input_multiplicities) = 1")

        if input_multiplicities[0] != 1:
            return None

        return [1]

    def set_multiplicities(self, instance, input_multiplicities, output_multiplicities):
        pass
