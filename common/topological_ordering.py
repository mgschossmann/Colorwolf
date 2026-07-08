# Post order traversal for graphs. Whenever it detects back-edges, it saves
# the whole cycle in order to report all cycles when finishing.

class TopologicalOrderingNode:
    def __init__(self, ordering, original):
        self.ordering = ordering
        self.original = original
        self.sources = []
        self.ordering.nodes.append(self)
        self.on_stack = False
        self.completed = False

    def add_source(self, source):
        self.sources.append(source)

    def visit(self, index):
        while index < len(self.sources) and self.sources[index].completed:
            index += 1
        if index == len(self.sources):
            self.complete()
            self.on_stack = False
        else:
            self.ordering.stack.append((self, index+1))
            self.on_stack = True
            if self.sources[index].on_stack:
                self.ordering._register_cycle(self.sources[index])
            else:
                self.ordering.stack.append((self.sources[index], 0))

    def complete(self):
        self.completed = True
        self.ordering.post_order.append(self)

class TopologicalOrdering:
    def __init__(self):
        self.nodes = []
        self.stack = []
        self.post_order = []
        self.cycles = []

    def compute(self):
        remaining_nodes = self.nodes[:]
        while len(remaining_nodes) > 0:
            node = remaining_nodes.pop()
            if node.completed:
                continue
            node.visit(0)
            while len(self.stack) > 0:
                node, index = self.stack.pop()
                node.visit(index)

    def _register_cycle(self, start_node):
        index = None
        for i, (node, _) in enumerate(self.stack):
            if node == start_node:
                index = i
        self.cycles.append(self.stack[index:])

    def has_cycles(self):
        return len(self.cycles) != 0

    def get_cycles(self):
        return [
            [(node.original, index) for node, index in cycle]
            for cycle in self.cycles
        ]

    def get_order(self):
        return [node.original for node in self.post_order]
