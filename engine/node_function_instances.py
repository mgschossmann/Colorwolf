from abc import ABC, abstractmethod
from engine import values
from common import util

class NodeFunctionInstance(ABC):
    def __init__(self, graph_instance, node_function, node_instance):
        self.node_function = node_function
        self.node_instance = node_instance
        self.graph_instance = graph_instance

        self.sources = [s.instances[graph_instance] for s in node_function.sources]
        self.sinks = [s.instances[graph_instance] for s in node_function.sinks]

        self.node_function.instances.update({self.graph_instance: self})

    @property
    def node(self):
        return self.node_function.node

    @abstractmethod
    def precompile(self, context):
        pass

    @abstractmethod
    def compile(self, context):
        pass

    @abstractmethod
    def provides_operations(self, prog):
        pass

    @abstractmethod
    def collect_operations(self, prog):
        pass

    @abstractmethod
    def execute(self, context):
        pass

    @abstractmethod
    def preexecute_const(self, context):
        pass

    @abstractmethod
    def execute_const(self, context):
        pass

    def deregister(self):
        self.node_function.instances.pop(self.graph_instance)



class DefaultNodeFunctionInstance(NodeFunctionInstance):
    """
        This NodeFunctionInstance just forwards all calls to the methods defined in the nodes.
    """

    def precompile(self, context):
        deduction_error = False

        input_constnesses = [input.get_constness() for input in self.node_instance.inputs]
        output_constnesses = self.node.prededuce_constnesses(self.node_instance, input_constnesses)
        if output_constnesses is None:
            print(f"{self.node.__class__.__name__}.prededuce_constnesses({input_constnesses}) -> ", end="")
            print(util.print_bold_red("deduction failure"))
            deduction_error = True
            for output in self.node_instance.outputs:
                output.set_constness(True)
        else:
            self.node.preset_constnesses(self.node_instance, input_constnesses, output_constnesses)

        input_multiplicities = [input.get_multiplicity() for input in self.node_instance.inputs]
        output_multiplicities = self.node.prededuce_multiplicities(self.node_instance, input_multiplicities)
        if output_multiplicities is None:
            print(f"{self.node.__class__.__name__}.prededuce_multiplicities({input_multiplicities}) -> ", end="")
            print(util.print_bold_red("deduction failure"))
            deduction_error = True
            for output in self.node_instance.outputs:
                output.set_multiplicity(True)
        else:
            self.node.preset_multiplicities(self.node_instance, input_multiplicities, output_multiplicities)

        input_datatypes = [input.get_effective_datatype() for input in self.node_instance.inputs]
        output_datatypes = self.node.prededuce_datatypes(self.node_instance, input_datatypes)
        if output_datatypes is None:
            print(f"{self.node.__class__.__name__}.prededuce_types({input_datatypes}) -> ", end="")
            print(util.print_bold_red("deduction failure"))
            deduction_error = True
            for output in self.node_instance.outputs:
                output.set_datatype(values.Empty)
        else:
            self.node.preset_datatypes(self.node_instance, input_datatypes, output_datatypes)

        self.node_instance.set_deduction_error_state(deduction_error)

        self.preexecute_const(context)

        return not deduction_error

    def compile(self, context):
        if self.node_instance.deduction_error_state:
            return False

        deduction_error = False

        input_constnesses = [input.get_constness() for input in self.node_instance.inputs]
        output_constnesses = self.node.deduce_constnesses(self.node_instance, input_constnesses)
        if output_constnesses is None:
            print(f"{self.node.__class__.__name__}.deduce_constnesses({input_constnesses}) -> ", end="")
            print(util.print_bold_red("deduction failure"))
            deduction_error = True
            for output in self.node_instance.outputs:
                output.set_constness(True)
        else:
            self.node.set_constnesses(self.node_instance, input_constnesses, output_constnesses)

        input_multiplicities = [input.get_multiplicity() for input in self.node_instance.inputs]
        output_multiplicities = self.node.deduce_multiplicities(self.node_instance, input_multiplicities)
        if output_multiplicities is None:
            print(f"{self.node.__class__.__name__}.deduce_multiplicities({input_multiplicities}) -> ", end="")
            print(util.print_bold_red("deduction failure"))
            deduction_error = True
            for output in self.node_instance.outputs:
                output.set_multiplicity(True)
        else:
            self.node.set_multiplicities(self.node_instance, input_multiplicities, output_multiplicities)

        input_datatypes = [input.get_effective_datatype() for input in self.node_instance.inputs]
        output_datatypes = self.node.deduce_datatypes(self.node_instance, input_datatypes)
        if output_datatypes is None:
            print(f"{self.node.__class__.__name__}.deduce_types({input_datatypes}) -> ", end="")
            print(util.print_bold_red("deduction failure"))
            deduction_error = True
            for output in self.node_instance.outputs:
                output.set_datatype(values.Empty)
        else:
            self.node.set_datatypes(self.node_instance, input_datatypes, output_datatypes)

        self.node_instance.set_deduction_error_state(deduction_error)

        self.execute_const(context)

        return not deduction_error


    def provides_operations(self, prog):
        return self.node.instance_provides_operations(prog, self.node_instance)

    def collect_operations(self, prog):
        if self.node.instance_provides_operations(prog, self.node_instance):
            if not self.node_instance.deduction_error_state:
                self.node.collect_operations_for_instance(prog, self.node_instance)

    def execute(self, context):
        if not self.node_instance.deduction_error_state:
            self.node_instance.exception_wrapper(context, self.node.multi_instance_function)

    def preexecute_const(self, context):
        if not self.node_instance.deduction_error_state:
            self.node_instance.exception_wrapper(context, self.node.multi_instance_preconst_function)

    def execute_const(self, context):
        if not self.node_instance.deduction_error_state:
            self.node_instance.exception_wrapper(context, self.node.multi_instance_const_function)


class GroupInstanceNodeFunctionInstance(DefaultNodeFunctionInstance):
    # This class is incomplete.
    # Once completed, it implements a mechanism generating multiple functions per graph instance

    def precompile(self, context):
        deduction_error = False

        success = self.node_instance.group_instance.precompile(context)
        if not success:
            deduction_error = True
        self.node_instance.set_deduction_error_state(deduction_error)

        return not deduction_error

    def compile(self, context):
        deduction_error = False

        success = self.node_instance.group_instance.compile(context)
        if not success:
            deduction_error = True
        self.node_instance.set_deduction_error_state(deduction_error)

        return not deduction_error


class StorageNodeStoreFunctionInstance(NodeFunctionInstance):
    @property
    def load_function(self):
        return self.node_instance.functions[1]

    def precompile(self, context):
        self.constness = self.sources[0].get_constness()
        self.multiplicity = self.sources[0].get_multiplicity()
        self.datatype = self.sources[0].get_effective_datatype()
        return True

    def compile(self, context):
        input_constness = self.sources[0].get_constness()
        input_multiplicity = self.sources[0].get_multiplicity()
        input_datatype = self.sources[0].get_effective_datatype()

        if not self.constness == input_constness:
            print(util.print_bold_red("deduction failure: contness at StorageNode input changed after precompile"))
            self.node_instance.set_deduction_error_state(True)
            return False
        if not self.multiplicity == input_multiplicity:
            print(util.print_bold_red("deduction failure: multiplicity at StorageNode input changed after precompile"))
            self.node_instance.set_deduction_error_state(True)
            return False
        if not self.datatype.can_cast_from(input_datatype):
            print(util.print_bold_red("deduction failure: datatype at StorageNode input changed after precompile"))
            self.node_instance.set_deduction_error_state(True)
            return False

        self.node_instance.states[0].set_multiplicity(self.multiplicity)
        self.node_instance.outputs[0].set_multiplicity(self.multiplicity)

        self.sources[0].set_cast_function(self.datatype, input_datatype)
        self.node_instance.states[0].set_datatype(self.datatype)
        self.node_instance.outputs[0].set_datatype(self.datatype)

        self.node_instance.outputs[0].set_constness(False)

        self.node_instance.set_deduction_error_state(False)

        self.execute_const(context)

        return True

    def provides_operations(self, prog):
        return not self.constness

    def collect_operations(self, prog):
        if not self.node_instance.deduction_error_state:
            bundle = self.sources[0].get_nsvm_bundle(prog)
            self.node_instance.states[0].set_nsvm_bundle(prog, bundle)

    def multi_instance_function(self, instance, context):
        if not self.constness:
            for i in range(self.multiplicity):
                self.node_instance.states[0].set_value(i, self.sources[0].get_value(i))

    def multi_instance_const_function(self, instance, context):
        if self.constness:
            for i in range(self.multiplicity):
                v = self.sources[0].get_value(i)
                self.node_instance.states[0].set_value(i, v)
                self.load_function.sinks[0].set_value(i, v)

    def execute(self, context):
        self.node_instance.exception_wrapper(context, self.multi_instance_function)

    def preexecute_const(self, context):
        pass

    def execute_const(self, context):
        self.node_instance.exception_wrapper(context, self.multi_instance_const_function)

            

class StorageNodeLoadFunctionInstance(NodeFunctionInstance):
    @property
    def store_function(self):
        return self.node_instance.functions[0]

    def precompile(self, context):
        self.sinks[0].set_constness(False)
        self.sinks[0].set_multiplicity(1)
        self.sinks[0].set_datatype(values.Empty)
        return True

    def compile(self, context):
        self.sinks[0].set_constness(False)
        self.sinks[0].set_multiplicity(self.store_function.multiplicity)
        self.sinks[0].set_datatype(self.store_function.datatype)
        return True

    def provides_operations(self, prog):
        return True

    def collect_operations(self, prog):
        if not self.node_instance.deduction_error_state:
            if self.store_function.constness:
                bundle = self.store_function.datatype.load_array_as_nsvm_constant(prog, self.node_instance.states[0].values)
            else:
                bundle = self.node_instance.states[0].get_nsvm_bundle(prog)
            self.sinks[0].set_nsvm_bundle(prog, bundle)

    def multi_instance_function(self, instance, context):
        if not self.store_function.constness:
            for i in range(self.store_function.multiplicity):
                self.sinks[0].set_value(i, self.node_instance.states[0].get_value(i))

    def multi_instance_const_function(self, instance, context):
        pass

    def execute(self, context):
        self.node_instance.exception_wrapper(context, self.multi_instance_function)

    def preexecute_const(self, context):
        pass

    def execute_const(self, context):
        self.node_instance.exception_wrapper(context, self.multi_instance_const_function)
