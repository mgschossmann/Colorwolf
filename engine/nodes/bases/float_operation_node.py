from engine import values
from .elementwise_polymorphic_node import ElementwisePolymorphicNode

class FloatOperationNode(ElementwisePolymorphicNode):
    supported_datatypes = [
        values.Float,
        values.RGBColor,
        values.Vector2d,
        values.Vector3d
    ]

    @property
    def nsvm_functions(self):
        return {
            values.Float: self.nsvm_function,
            values.RGBColor: self.nsvm_function,
            values.Vector2d: self.nsvm_function,
            values.Vector3d: self.nsvm_function
        }

    def per_element_function(self, *args):
        return self.python_function(*args)
