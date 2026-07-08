from . import nsvm

class AssembledProgram:
    def __init__(self, program):
        self.operation_structs = (nsvm.StructOperation * len(program.operations))()

        for op, op_struct in zip(program.operations, self.operation_structs):
            op.fill_struct_operation(op_struct)
