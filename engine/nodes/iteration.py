import math
from engine import values
from engine.base_node import BaseNode
from engine.nsvm_backend.nsvm.random_sequence import generate_random_sequence, generate_random_permutation
from common import model


class AscendingIntegersNode(model.nodes.AscendingIntegersNode, BaseNode):
    def multi_instance_anyconst_function(self, instance, context):
        start = instance.inputs[0].get_value(0).value

        for i in range(instance._multiplicity):
            instance.outputs[0].set_value(i, values.Integer(i+start))

    def deduce_multiplicities(self, instance, input_multiplicities):
        if len(input_multiplicities) != 2:
            raise ValueError("AscendingIntegersNode.deduce_multiplicities expects len(input_multiplicities) = 2")

        if input_multiplicities[0] != 1 or input_multiplicities[1] != 1:
            return None

        length = max(0, instance.inputs[1].get_value(0).value)
        return [length]

    def set_multiplicities(self, instance, input_multiplicities, output_multiplicities):
        instance._multiplicity = output_multiplicities[0]
        instance.outputs[0].set_multiplicity(instance._multiplicity)

    def collect_operations_for_instance(self, prog, instance):
        pass    # always const (as there are only const inputs)


class RandomNode(model.nodes.RandomNode, BaseNode):
    def multi_instance_anyconst_function(self, instance, context):
        seed = math.floor(instance.inputs[0].get_value(0).value)

        random_values = generate_random_sequence(seed, instance._multiplicity)

        for i in range(instance._multiplicity):
            instance.outputs[0].set_value(i, values.Float(random_values[i]))

    def collect_operations_for_instance(self, prog, instance):
        if instance._datatype == values.Integer:
            seed = instance.inputs[0].get_nsvm_bundle(prog).value
        if instance._datatype == values.Float:
            seed_float = instance.inputs[0].get_nsvm_bundle(prog).value
            seed = prog.floor(seed_float)

        random_values = prog.random(seed, additional_length=instance._multiplicity)

        instance.outputs[0].set_nsvm_bundle(prog, values.Float.wbundle(random_values))

    def deduce_multiplicities(self, instance, input_multiplicities):
        if len(input_multiplicities) != 2:
            raise ValueError("RandomNode.deduce_multiplicities expects len(input_multiplicities) = 2")

        if input_multiplicities[0] != 1 or input_multiplicities[1] != 1:
            return None

        length = max(0, instance.inputs[1].get_value(0).value)
        return [length]

    def set_multiplicities(self, instance, input_multiplicities, output_multiplicities):
        instance._multiplicity = output_multiplicities[0]
        instance.outputs[0].set_multiplicity(instance._multiplicity)

    def deduce_datatypes(self, instance, input_datatypes):
        if len(input_datatypes) != 2:
            raise ValueError("RandomNode.deduce_datatypes expects len(input_datatypes) = 2")

        if not values.Integer.can_cast_from(input_datatypes[1]):
            return None

        if values.Integer.can_cast_from(input_datatypes[0]):
            return [values.Float]
        if values.Float.can_cast_from(input_datatypes[0]):
            return [values.Float]
        else:
            return None

    def set_datatypes(self, instance, input_datatypes, output_datatypes):
        instance.inputs[1].set_cast_function(values.Integer, input_datatypes[1])

        if values.Integer.can_cast_from(input_datatypes[0]):
            instance.inputs[0].set_cast_function(values.Integer, input_datatypes[0])
            instance._datatype = values.Integer
        if values.Float.can_cast_from(input_datatypes[0]):
            instance.inputs[0].set_cast_function(values.Float, input_datatypes[0])
            instance._datatype = values.Float

        instance.outputs[0].set_datatype(values.Float)


class RandomPermutationNode(model.nodes.RandomPermutationNode, BaseNode):    
    def multi_instance_anyconst_function(self, instance, context):
        seed = math.floor(instance.inputs[0].get_value(0).value)
        permuted_length = instance.inputs[2].get_value(0).value

        random_values = generate_random_permutation(seed, instance._multiplicity, permuted_length)

        for i in range(instance._multiplicity):
            instance.outputs[0].set_value(i, values.Integer(random_values[i]))

    def collect_operations_for_instance(self, prog, instance):
        if instance._datatype == values.Integer:
            seed = instance.inputs[0].get_nsvm_bundle(prog).value
        if instance._datatype == values.Float:
            seed_float = instance.inputs[0].get_nsvm_bundle(prog).value
            seed = prog.floor(seed_float)

        permuted_length = instance.inputs[2].get_nsvm_bundle(prog).value

        random_values = prog.randomPermutation(seed, permuted_length, additional_length=instance._multiplicity)

        instance.outputs[0].set_nsvm_bundle(prog, values.Integer.wbundle(random_values))

    def deduce_multiplicities(self, instance, input_multiplicities):
        if len(input_multiplicities) != 3:
            raise ValueError("RandomPermutationNode.deduce_multiplicities expects len(input_multiplicities) = 3")

        if input_multiplicities[0] != 1 or input_multiplicities[1] != 1 or input_multiplicities[2] != 1:
            return None

        length = max(0, instance.inputs[1].get_value(0).value)
        return [length]

    def set_multiplicities(self, instance, input_multiplicities, output_multiplicities):
        instance._multiplicity = output_multiplicities[0]
        instance.outputs[0].set_multiplicity(instance._multiplicity)

    def deduce_datatypes(self, instance, input_datatypes):
        if len(input_datatypes) != 3:
            raise ValueError("RandomPermutationNode.deduce_datatypes expects len(input_datatypes) = 3")

        if not values.Integer.can_cast_from(input_datatypes[1]):
            return None

        if not values.Integer.can_cast_from(input_datatypes[2]):
            return None

        if values.Integer.can_cast_from(input_datatypes[0]):
            return [values.Integer]
        if values.Float.can_cast_from(input_datatypes[0]):
            return [values.Integer]
        else:
            return None

    def set_datatypes(self, instance, input_datatypes, output_datatypes):
        instance.inputs[1].set_cast_function(values.Integer, input_datatypes[1])
        instance.inputs[2].set_cast_function(values.Integer, input_datatypes[2])

        if values.Integer.can_cast_from(input_datatypes[0]):
            instance.inputs[0].set_cast_function(values.Integer, input_datatypes[0])
            instance._datatype = values.Integer
        if values.Float.can_cast_from(input_datatypes[0]):
            instance.inputs[0].set_cast_function(values.Float, input_datatypes[0])
            instance._datatype = values.Float

        instance.outputs[0].set_datatype(values.Integer)


class ConcatenateNode(model.nodes.ConcatenateNode, BaseNode):
    def multi_instance_anyconst_function(self, instance, context):
        for i in range(instance._multiplicity):
            if i < instance._first_multiplicity:
                instance.outputs[0].set_value(i, instance.inputs[0].get_value(i).clone())
            else:
                instance.outputs[0].set_value(i, instance.inputs[1].get_value(i-instance._first_multiplicity).clone())

    def collect_operations_for_instance(self, prog, instance):
        datatype = instance.outputs[0]._datatype
        input_bundle0 = instance.inputs[0].get_nsvm_bundle(prog)
        input_bundle1 = instance.inputs[1].get_nsvm_bundle(prog)

        wvalues = [
            prog.concatenate_wvalues(
                nsvm_datatype,
                getattr(input_bundle0, field_name),
                getattr(input_bundle1, field_name),
                additional_length1=instance._first_multiplicity,
                additional_length2=instance._second_multiplicity
            )
            for nsvm_datatype, field_name
            in zip(datatype.nsvm_datatypes, datatype.field_names)
        ]

        instance.outputs[0].set_nsvm_bundle(prog, datatype.wbundle(*wvalues))

    def deduce_multiplicities(self, instance, input_multiplicities):
        if len(input_multiplicities) != len(self.inputs):
            raise ValueError("GroupOutputNode.deduce_multiplicities expects len(input_multiplicities) = len(self.inputs)")
        return [sum(input_multiplicities)]

    def set_multiplicities(self, instance, input_multiplicities, output_multiplicities):
        instance._first_multiplicity = input_multiplicities[0]
        instance._second_multiplicity = input_multiplicities[1]
        instance._multiplicity = sum(input_multiplicities)
        instance.outputs[0].set_multiplicity(instance._multiplicity)

    deduce_datatypes = BaseNode.generate_deduce_datatypes_for_homogenously_typed_node(values.all_in_casting_preference_order)

    set_datatypes = BaseNode.generate_set_datatypes_for_homogenously_typed_node()


class ReverseNode(model.nodes.ReverseNode, BaseNode):
    def multi_instance_anyconst_function(self, instance, context):
        multiplicity = instance.outputs[0]._multiplicity

        for i in range(multiplicity):
            instance.outputs[0].set_value(i, instance.inputs[0].get_value(multiplicity-1-i))

    def collect_operations_for_instance(self, prog, instance):
        datatype = instance.outputs[0]._datatype
        input_bundle = instance.inputs[0].get_nsvm_bundle(prog)

        wvalues = [
            prog.reverse_wvalue(
                nsvm_datatype,
                getattr(input_bundle, field_name)
            )
            for nsvm_datatype, field_name
            in zip(datatype.nsvm_datatypes, datatype.field_names)
        ]

        instance.outputs[0].set_nsvm_bundle(prog, datatype.wbundle(*wvalues))


    deduce_datatypes = BaseNode.generate_deduce_datatypes_for_homogenously_typed_node(values.all_in_casting_preference_order)

    set_datatypes = BaseNode.generate_set_datatypes_for_homogenously_typed_node()


class ArrayAccessNode(model.nodes.ArrayAccessNode, BaseNode):
    def multi_instance_anyconst_function(self, instance, context):
        for i in range(instance.outputs[0]._multiplicity):
            if instance._increment_index:
                index = instance.inputs[1].get_value(i).value
            else:
                index = instance.inputs[1].get_value(0).value

            if index in range(instance._array_multiplicity):
                out = instance.inputs[0].get_value(index)
            else:
                if instance._increment_fallback:
                    fallback = instance.inputs[2].get_value(i)
                else:
                    fallback = instance.inputs[2].get_value(0)
                out = fallback

            instance.outputs[0].set_value(i, out)

    def collect_operations_for_instance(self, prog, instance):
        array_bundle = instance.inputs[0].get_nsvm_bundle(prog)
        indices = instance.inputs[1].get_nsvm_bundle(prog).value
        fallback_values = instance.inputs[2].get_nsvm_bundle(prog)

        wvalues = [
            prog.read_elements_from_array(array_wvalue.nsvm_datatype, array_wvalue, indices, fallback_wvalue)
            for array_wvalue, fallback_wvalue in zip(array_bundle.values, fallback_values.values)
        ]

        instance.outputs[0].set_nsvm_bundle(prog, instance.outputs[0]._datatype.wbundle(*wvalues))

    def deduce_datatypes(self, instance, input_datatypes):
        if len(input_datatypes) != 3:
            raise ValueError("ArrayAccessNode.deduce_datatypes expects len(input_datatypes) = 3")

        if not values.Integer.can_cast_from(input_datatypes[1]):
            return None

        supported_types = values.all_in_casting_preference_order

        for output_datatype in supported_types:
            if output_datatype.can_cast_from(input_datatypes[0]) and output_datatype.can_cast_from(input_datatypes[2]):
                return [output_datatype]

        return None

    def set_datatypes(self, instance, input_datatypes, output_datatypes):
        instance.outputs[0].set_datatype(output_datatypes[0])

        instance.inputs[0].set_cast_function(output_datatypes[0], input_datatypes[0])
        instance.inputs[1].set_cast_function(values.Integer, input_datatypes[1])
        instance.inputs[2].set_cast_function(output_datatypes[0], input_datatypes[2])

    def deduce_multiplicities(self, instance, input_multiplicities):
        if len(input_multiplicities) != 3:
            raise ValueError("ArrayAccessNode.deduce_multiplicities expects len(input_multiplicities) = 3")

        if input_multiplicities[1] == 1:
            output_multiplicity = input_multiplicities[2]
        elif input_multiplicities[2] == 1:
            output_multiplicity = input_multiplicities[1]
        elif input_multiplicities[1] == input_multiplicities[2]:
            output_multiplicity = input_multiplicities[1]
        else:
            return None

        return [output_multiplicity]

    def set_multiplicities(self, instance, input_multiplicities, output_multiplicities):
        instance.outputs[0].set_multiplicity(output_multiplicities[0])
        instance._array_multiplicity = input_multiplicities[0]
        instance._increment_index = input_multiplicities[1] != 1
        instance._increment_fallback = input_multiplicities[2] != 1


class ArrayReplaceNode(model.nodes.ArrayReplaceNode, BaseNode):
    def multi_instance_anyconst_function(self, instance, context):
        # copy values
        for i in range(instance.outputs[0]._multiplicity):
            if instance._increment_input:
                instance.outputs[0].set_value(i, instance.inputs[0].get_value(i))
            else:
                instance.outputs[0].set_value(i, instance.inputs[0].get_value(0))

        for i in range(instance._multiplicity):
            if instance._increment_index:
                index = instance.inputs[1].get_value(i).value
            else:
                index = instance.inputs[1].get_value(0).value

            if index in range(instance.outputs[0]._multiplicity):
                if instance._increment_value:
                    instance.outputs[0].set_value(index, instance.inputs[2].get_value(i))
                else:
                    instance.outputs[0].set_value(index, instance.inputs[2].get_value(0))

    def collect_operations_for_instance(self, prog, instance):
        array_bundle = instance.inputs[0].get_nsvm_bundle(prog)
        indices = instance.inputs[1].get_nsvm_bundle(prog).value
        values_bundle = instance.inputs[2].get_nsvm_bundle(prog)

        wvalues = [
            prog.replace_elements_in_array(array_wvalue.nsvm_datatype, array_wvalue, indices, values_wvalue)
            for array_wvalue, values_wvalue in zip(array_bundle.values, values_bundle.values)
        ]

        instance.outputs[0].set_nsvm_bundle(prog, instance.outputs[0]._datatype.wbundle(*wvalues))

    def deduce_datatypes(self, instance, input_datatypes):
        if len(input_datatypes) != 3:
            raise ValueError("ArrayReplaceNode.deduce_datatypes expects len(input_datatypes) = 3")

        if not values.Integer.can_cast_from(input_datatypes[1]):
            return None

        supported_types = values.all_in_casting_preference_order

        for output_datatype in supported_types:
            if output_datatype.can_cast_from(input_datatypes[0]) and output_datatype.can_cast_from(input_datatypes[2]):
                return [output_datatype]

        return None

    def set_datatypes(self, instance, input_datatypes, output_datatypes):
        instance.outputs[0].set_datatype(output_datatypes[0])

        instance.inputs[0].set_cast_function(output_datatypes[0], input_datatypes[0])
        instance.inputs[1].set_cast_function(values.Integer, input_datatypes[1])
        instance.inputs[2].set_cast_function(output_datatypes[0], input_datatypes[2])

    def deduce_multiplicities(self, instance, input_multiplicities):
        if len(input_multiplicities) != 3:
            raise ValueError("ArrayReplaceNode.deduce_multiplicities expects len(input_multiplicities) = 3")

        if input_multiplicities[1] == 1 or input_multiplicities[2] == 1 or input_multiplicities[1] == input_multiplicities[2]:
            return [input_multiplicities[0]]
        else:
            return None

    def set_multiplicities(self, instance, input_multiplicities, output_multiplicities):
        instance.outputs[0].set_multiplicity(output_multiplicities[0])

        if input_multiplicities[1] == 1:
            instance._multiplicity = input_multiplicities[2]
        else:
            instance._multiplicity = input_multiplicities[1]

        instance._increment_input = input_multiplicities[0] != 1
        instance._increment_index = input_multiplicities[1] != 1
        instance._increment_value = input_multiplicities[2] != 1
