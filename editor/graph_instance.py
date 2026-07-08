class GraphInstance:
    def __init__(self, root, instancing_nodes=[]):
        self.root = root
        self.instancing_nodes = instancing_nodes
        if len(instancing_nodes) == 0:
            self.graph = self.root
        else:
            self.graph = instancing_nodes[-1].group

    def __eq__(self, other):
        return self.root == other.root and self.instancing_nodes == other.instancing_nodes

    def __hash__(self):
        return hash((self.root, *self.instancing_nodes))

    def is_step_instance(self):
        return len(self.instancing_nodes) == 0 and self.root.is_step()

    def is_group_instance(self):
        return not self.is_step_instance()

    def is_dummy(self):
        return self.root is None

    def open_group(self, node):
        return GraphInstance(self.root, self.instancing_nodes + [node])

    def is_within_node_or_step(self, node_or_step):
        return node_or_step == self.root or node_or_step in self.instancing_nodes