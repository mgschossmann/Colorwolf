from engine import values
from engine.base_node import BaseNode

class ElementwisePolymorphicNode(BaseNode):
    supported_datatypes = [
        values.Boolean,
        values.Integer,
        values.Float,
        values.RGBColor,
        values.Vector2d,
        values.Vector3d
    ]

    def function(self, instance, fn_context):
        datatype = instance.outputs[0]._datatype
        inputs = [instance.get_input(i, fn_context) for i in range(len(instance.inputs))]

        field_values = [
            self.per_element_function(*[getattr(inputs[i], field_name) for i in range(len(instance.inputs))])
            for field_name
            in datatype.field_names
        ]

        instance.set_output(0, fn_context, datatype(*field_values))

    def collect_operations_for_instance(self, prog, instance):
        datatype = instance.outputs[0]._datatype
        input_bundles = [instance.inputs[i].get_nsvm_bundle(prog) for i in range(len(instance.inputs))]

        wvalues = [
            self.nsvm_functions[datatype](prog, *[getattr(input_bundles[i], field_name) for i in range(len(instance.inputs))])
            for nsvm_datatype, field_name
            in zip(datatype.nsvm_datatypes, datatype.field_names)
        ]

        instance.outputs[0].set_nsvm_bundle(prog, datatype.wbundle(*wvalues))

    def deduce_datatypes(self, instance, input_datatypes):
        deduce_datatypes_homogenous = BaseNode.generate_deduce_datatypes_for_homogenously_typed_node(self.supported_datatypes)
        return deduce_datatypes_homogenous(self, instance, input_datatypes)
            
    set_datatypes = BaseNode.generate_set_datatypes_for_homogenously_typed_node()
