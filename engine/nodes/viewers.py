from engine import values
from engine.base_node import BaseNode
from .bases import ViewerNode
from common import model


class NumberViewerNode(model.nodes.NumberViewerNode, ViewerNode):
    def multi_instance_anyconst_function(self, instance, context):
        for i in range(instance._multiplicity):
            in_val = instance.inputs[0].get_value(i)
            instance.feedbacks[0].set_value(i, in_val.clone())

    def collect_operations_for_instance(self, prog, instance):
        in_val = instance.inputs[0].get_nsvm_bundle(prog)
        instance.feedbacks[0].set_nsvm_bundle(prog, in_val)

    def set_constnesses(self, instance, input_constnesses, output_constnesses):
        instance._execute_in_const_function = input_constnesses[0]
        instance.feedbacks[0].set_constness(input_constnesses[0])

    def deduce_multiplicities(self, instance, input_multiplicities):
        if len(input_multiplicities) != 1:
            raise ValueError("NumberViewerNode.deduce_multiplicities expects len(input_multiplicities) = 1")
        return []

    def set_multiplicities(self, instance, input_multiplicities, output_multiplicities):
        instance._multiplicity = input_multiplicities[0]
        instance.feedbacks[0].set_multiplicity(instance._multiplicity)

    def preset_multiplicities(self, instance, input_multiplicities, output_multiplicities):
        instance._multiplicity = input_multiplicities[0]

    def deduce_datatypes(self, instance, input_datatypes):
        if len(input_datatypes) != 1:
            raise ValueError("NumberViewerNode.deduce_datatypes expects len(input_datatypes) = 1")
        if values.Integer.can_cast_from(input_datatypes[0]):
            return []
        if values.Float.can_cast_from(input_datatypes[0]):
            return []
        if values.Vector2d.can_cast_from(input_datatypes[0]):
            return []
        if values.Vector3d.can_cast_from(input_datatypes[0]):
            return []
        return None

    def set_datatypes(self, instance, input_datatypes, output_datatypes):
        if values.Integer.can_cast_from(input_datatypes[0]):
            datatype = values.Integer
        elif values.Float.can_cast_from(input_datatypes[0]):
            datatype = values.Float
        elif values.Vector2d.can_cast_from(input_datatypes[0]):
            datatype = values.Vector2d
        elif values.Vector3d.can_cast_from(input_datatypes[0]):
            datatype = values.Vector3d
        instance.inputs[0].set_cast_function(datatype, input_datatypes[0])
        instance.feedbacks[0].set_datatype(datatype)


class ColorViewerNode(model.nodes.ColorViewerNode, ViewerNode):    
    def multi_instance_anyconst_function(self, instance, context):
        for i in range(instance._multiplicity):
            in_val = instance.inputs[0].get_value(i)
            instance.feedbacks[0].set_value(i, in_val)

    def set_constnesses(self, instance, input_constnesses, output_constnesses):
        instance._execute_in_const_function = input_constnesses[0]
        instance.feedbacks[0].set_constness(input_constnesses[0])

    def collect_operations_for_instance(self, prog, instance):
        in_val = instance.inputs[0].get_nsvm_bundle(prog)
        instance.feedbacks[0].set_nsvm_bundle(prog, in_val)

    def deduce_multiplicities(self, instance, input_multiplicities):
        if len(input_multiplicities) != 1:
            raise ValueError("ColorViewerNode.deduce_multiplicities expects len(input_multiplicities) = 1")
        return []

    def set_multiplicities(self, instance, input_multiplicities, output_multiplicities):
        instance._multiplicity = input_multiplicities[0]
        instance.feedbacks[0].set_multiplicity(instance._multiplicity)


# not a subclass of ViewerNode, because it does not have to update its display during runtime
class TypeViewerNode(model.nodes.TypeViewerNode, BaseNode):
    def multi_instance_function(self, instance, context):
        pass

    def collect_operations_for_instance(self, prog, instance):
        pass

    def deduce_constnesses(self, instance, input_constnesses):
        if len(input_constnesses) != 1:
            raise ValueError("TypeViewerNode.deduce_constnesses expects len(input_constnesses) = 1")
        return []

    def set_constnesses(self, instance, input_constnesses, output_constnesses):
        pass

    def deduce_multiplicities(self, instance, input_multiplicities):
        if len(input_multiplicities) != 1:
            raise ValueError("TypeViewerNode.deduce_multiplicities expects len(input_multiplicities) = 1")
        return []

    def set_multiplicities(self, instance, input_multiplicities, output_multiplicities):
        pass

    def deduce_datatypes(self, instance, input_datatypes):
        if len(input_datatypes) != 1:
            raise ValueError("TypeViewerNode.deduce_datatypes expects len(input_datatypes) = 1")
        return []

    def set_datatypes(self, instance, input_datatypes, output_datatypes):
        pass

    def multi_instance_preconst_function(self, instance, context):
        pass    # prevent unwanted updates during precompile
