from engine.graph_instance import GraphInstance

from common import model

from engine.replayed_object import ReplayedObject, replayedmethod


class NodeOutput(model.NodeOutput, ReplayedObject):
    def __init__(self, parent, title, datatype):
        super().__init__(parent, title, datatype)
        self.instances = {}


class NodeInput(model.NodeInput, ReplayedObject):
    def __init__(self, parent, title, datatype, *args, requires_const=False):
        super().__init__(parent, title, datatype, *args, requires_const=requires_const)
        self.instances = {}

        self.reset_cached_compilation_feedback()
    
    @replayedmethod
    def set_static(self):
        super().set_static()

        for input_instance in self.instances.values():
            input_instance.set_static()

        if self.parent.graph is not None:
            self.parent.graph.invalidate_topological_sorting()
    
    @replayedmethod
    def set_static_value(self, new_value: model.values.BaseValue, temporary: bool = False):
        super().set_static_value(new_value, temporary)
        self.parent.graph.invalidate_static_inputs(self.parent)

    @replayedmethod(reference_parameters={"graph_instance"})
    def increment_event_counter(self, graph_instance: GraphInstance | None):
        if graph_instance is None:
            return
        if graph_instance not in self.instances:
            return
        node_input_instance = self.instances[graph_instance]
        node_input_instance.increment_event_counter()
#
    @replayedmethod(reference_parameters={"source"})
    def connect(self, source: NodeOutput):
        super().connect(source)

        for input_instance in self.instances.values():
            input_instance.connect(source)

        if self.parent.graph is not None:
            self.parent.graph.invalidate_topological_sorting()
    
    def get_nsvm_bundle(self, prog):
        """
            only called when the input is not connected (and therefore constant)
        """
        
        return self.value.load_as_nsvm_constant(prog)

    def reset_cached_compilation_feedback(self):
        self.cached_compilation_feedback = None

    def collect_compilation_feedback(self):
        new_feedback = (self.permanent_input_id, self.recursive)
        if new_feedback == self.cached_compilation_feedback:
            return None
        self.cached_compilation_feedback = new_feedback
        return new_feedback


class NodeState(model.NodeState):
    def __init__(self, parent, title, datatype, *args, force_single=False):
        super().__init__(parent, title, datatype, *args, force_single=force_single)
        self.instances = {}


class NodeFeedback(model.NodeFeedback):
    def __init__(self, parent, title, datatype):
        super().__init__(parent, title, datatype)
        self.instances = {}