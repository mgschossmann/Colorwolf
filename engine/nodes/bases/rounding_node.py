from engine import values
from engine.base_node import BaseNode

class RoundingNode(BaseNode):
    def function(self, instance, fn_context):
        value = instance.get_input(0, fn_context).value
        instance.set_output(0, fn_context, values.Integer(self.python_function(value)))

    def collect_operations_for_instance(self, prog, instance):
        value = instance.inputs[0].get_nsvm_bundle(prog).value

        if instance._datatype == values.Integer:
            out = value
        else:
            out = self.nsvm_function(prog, value)
        instance.outputs[0].set_nsvm_bundle(prog, values.Integer.wbundle(out))

    deduce_datatypes = BaseNode.generate_deduce_datatypes_for_homogenously_typed_node([
        values.Integer,
        values.Float
    ])

    def set_datatypes(self, instance, input_datatypes, output_datatypes):
        instance._datatype = self.deduce_datatypes(instance, input_datatypes)[0]

        for input, input_datatype in zip(instance.inputs, input_datatypes):
            input.set_cast_function(instance._datatype, input_datatype)

        instance.outputs[0].set_datatype(values.Integer)
