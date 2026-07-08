from engine.node_instance import NodeInstance

from common import util

class GraphInstance():
    def __init__(self, graph):
        self.graph = graph
        self.graph.instances.append(self)

        for node in graph.nodes:
            NodeInstance(self, node)

        self.function_valid = False

        self.sorted_node_instances = [n.instances[self] for n in graph.ordered_nodes]
        self.sorted_function_instances = [f.instances[self] for f in graph.ordered_functions]

        self.modified_variables = []
        self.event_inputs_needing_flush = []

    def deregister(self):
        self.graph.instances.remove(self)

        for node in self.graph.nodes:
            node.instances[self].deregister()


    def execute(self, context):
        for input in self.event_inputs_needing_flush:
            input.flush_event_counter()

        for fui in self.sorted_function_instances:
            fui.execute(context)


    def invalidate_function(self):
        self.function_valid = False

    def on_topological_sorting_invalidated(self):
        self.invalidate_function()


    def precompile(self, context):
        failed = False

        if not self.graph.sort_functions_if_needed():
            failed = True

        # precompilation is necessary to find out the correct types and multiplicities for StorageNodes
        for function_instance in self.sorted_function_instances:
            success = function_instance.precompile(context)
            if not success:
                failed = True

        return not failed


    def compile_if_needed(self, context):
        if not self.function_valid:
            self.compile(context)

    def compile(self, context):
        failed = False

        self.function_valid = True
        if not self.graph.sort_functions_if_needed():
            failed = True


        if not self.precompile(context):
            failed = True

        # check constnesses, multiplicities, and types:
        for function_instance in self.sorted_function_instances:
            function_instance.node_instance.set_variable_conflict_state(False)
            success = function_instance.compile(context)
            if not success:
                failed = True


        # find all modified variables
        all_variables = {}
        variables_with_conflicts = {}
        for node_instance in self.sorted_node_instances:
            variables_and_indices = node_instance.node.get_modified_variables(node_instance, context)
            for variable, indices in variables_and_indices:
                if variable in all_variables:
                    old_indices = all_variables[variable]
                    new_indices = set(old_indices).union(set(indices))
                    if len(new_indices) != len(old_indices) + len(indices):
                        failed = True
                        if variable not in variables_with_conflicts:
                            variables_with_conflicts[variable] = set()
                        variables_with_conflicts[variable] = variables_with_conflicts[variable].union(set(old_indices).intersection(set(indices)))
                    all_variables[variable] = new_indices
                else:
                    all_variables[variable] = indices
        self.modified_variables = list(all_variables.items())

        conflicting_instances = set()

        for variable, indices in variables_with_conflicts.items():
            for node_instance in self.sorted_node_instances:
                variables_and_indices = node_instance.node.get_modified_variables(node_instance, context)
                for v, idx in variables_and_indices:
                    if v is variable and len(set(idx).intersection(indices)) != 0:
                        conflicting_instances.add(node_instance)

            if indices == set(range(variable.length)):
                print(util.print_bold_red(f"In graph \"{self.graph.name.value}\": Variable \"{variable.name.value}\" has conflicting writes"))
            else:
                indices_str = ", ".join(str(i) for i in sorted(indices))
                print(util.print_bold_red(f"In graph \"{self.graph.name.value}\": Variable \"{variable.name.value}\" has conflicting writes (for indices {indices_str})"))

        for conflicting_instance in conflicting_instances:
            conflicting_instance.set_variable_conflict_state(True)

        # find all static event inputs -> they need to be flushed on each iteration
        self.event_inputs_needing_flush = []
        for node_instance in self.sorted_node_instances:
            for input in node_instance.inputs:
                if input.needs_event_counter_flush():
                    self.event_inputs_needing_flush.append(input)


        #print("compiled instance of", self.graph.name.value)

        return not failed

    def reset_cached_compilation_feedback(self):
        for node in self.graph.nodes:
            node.instances[self].reset_cached_compilation_feedback()

    def collect_compilation_feedback(self, feedback_buffers):
        node_compilation_feedback = [cf for cf in (node.instances[self].collect_compilation_feedback(feedback_buffers) for node in self.graph.nodes) if cf is not None]
        group_instances = [(node.permanent_node_id, node.instances[self].group_instance) for node in self.graph.nodes if node.is_group_instance_node()]
        group_instance_compilation_feedback = [
            (pnid, *cf)
            for pnid, cf in ((pnid, group_instance.collect_compilation_feedback(feedback_buffers)) for pnid, group_instance in group_instances)
            if cf is not None
        ]
        if len(node_compilation_feedback) + len(group_instance_compilation_feedback) == 0:
            return None
        return (node_compilation_feedback, group_instance_compilation_feedback)

    def collect_operations(self, prog):
        for function_instance in self.sorted_function_instances:
            function_instance.collect_operations(prog)

    def collect_states(self, result):
        for node_instance in self.sorted_node_instances:
            node_instance.collect_states(result)

    def collect_feedbacks(self, result):
        for node_instance in self.sorted_node_instances:
            node_instance.collect_feedbacks(result)