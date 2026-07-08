from common import model
from engine.pipeline import Pipeline
from engine.io_setup import IOSetup

from engine.replayed_object import ReplayedObject, replayedmethod

class Model(model.Model, ReplayedObject):
    pipeline_class = Pipeline
    io_setup_class = IOSetup

    def __init__(self, main_loop, pipeline=None, io_setup=None):
        super().__init__(pipeline, io_setup)
        self.main_loop = main_loop

    @replayedmethod
    def set_pipeline(self, new_pipeline: model.Pipeline):
        if self.pipeline != new_pipeline:
            self.main_loop.global_reset_requested = True
        super().set_pipeline(new_pipeline)
        self.pipeline.reset_cached_compilation_feedback()
        self.pipeline.invalidate_all_compilation_feedback()

    @replayedmethod
    def terminate_program(self):
        self.main_loop.stop()

    def resolve_tree_path(self, tree_path):
        if len(tree_path) >= 1 and tree_path[0] == "pipeline":
            return self.pipeline.resolve_tree_path(tree_path[1:])
        if len(tree_path) >= 1 and tree_path[0] == "io_setup":
            return self.io_setup.resolve_tree_path(tree_path[1:])
        return super().resolve_tree_path(tree_path)