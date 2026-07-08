from engine.graph_instance import GraphInstance

class GroupInstance(GraphInstance):
    def __init__(self, group, parent_node_instance):
        super().__init__(group)

        self.parent_node_instance = parent_node_instance

        self.error_condition = False

    def set_error_condition(self, error_condition):
        if error_condition != self.error_condition:
            self.error_condition = error_condition
            if error_condition:
                self.graph.register_instance_with_error(self)
            else:
                self.graph.deregister_instance_with_error(self)

    def compile(self, context):
        success = super().compile(context)
        self.set_error_condition(not success)
        return success

    def deregister(self):
        self.set_error_condition(False)
        super().deregister()
