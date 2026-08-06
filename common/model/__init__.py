from .pipeline import Pipeline
from .variable import Variable
from .graph import Graph
from .step import Step
from .group import Group
from .step import ActivationOperator
from .group import GroupInput
from .group import GroupOutput
from .node_elements import NodeInput
from .node_elements import NodeOutput
from .node_elements import NodeState
from .node_elements import NodeFeedback
from .base_node import BaseNode
from .io_setup import IOSetup
from . import values

from . import nodes
from . import drivers
BaseNode.all_node_classes_by_id = nodes.all_node_classes_by_id


class Model:
    pipeline_class = Pipeline
    io_setup_class = IOSetup

    def __init__(self, pipeline, io_setup):
        if pipeline is None:
            pipeline = self.pipeline_class()
        if io_setup is None:
            io_setup = self.io_setup_class()
        self.pipeline = pipeline
        self.io_setup = io_setup
        self.pipeline.model = self
        self.io_setup.model = self
        self.reset_permanent_pipeline_id()

    def reset_permanent_pipeline_id(self):
        self.next_permanent_pipeline_id = 0
        self.pipeline.permanent_pipeline_id = self.get_next_permanent_pipeline_id()

    def get_next_permanent_pipeline_id(self):
        result = self.next_permanent_pipeline_id
        self.next_permanent_pipeline_id += 1
        return result

    def set_pipeline(self, new_pipeline):
        self.pipeline.model = None
        if new_pipeline is None:
            new_pipeline = self.pipeline_class()
        self.pipeline = new_pipeline
        self.pipeline.model = self
        self.pipeline.permanent_pipeline_id = self.get_next_permanent_pipeline_id()

    def terminate_program(self):
        pass


__all__ = [
    "ActivationOperator",
    "BaseNode",
    "Graph",
    "Group",
    "GroupInput",
    "GroupOutput",
    "IOSetup",
    "Model",
    "NodeFeedback",
    "NodeInput",
    "NodeOutput",
    "NodeState",
    "Pipeline",
    "Step",
    "Variable",
    "drivers",
    "nodes",
    "values"
]