from engine.base_node import BaseNode

class ViewerNode(BaseNode):
    def deduce_constnesses(self, instance, input_constnesses):
        if len(input_constnesses) != 1:
            raise ValueError("ViewerNode.deduce_constnesses expects len(input_constnesses) = 1")
        return []

    def multi_instance_preconst_function(self, instance, context):
        pass

    def preset_multiplicities(self, instance, input_multiplicities, output_multiplicities):
        pass

    def preset_datatypes(self, instance, input_datatypes, output_datatypes):
        pass
