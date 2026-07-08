from common import model
from editor.pipeline import Pipeline
from editor.io_setup import IOSetup
from editor.graph_instance import GraphInstance

from editor.recorded_object import RecordedObject, recordedmethod

class Model(model.Model, RecordedObject):
    pipeline_class = Pipeline
    io_setup_class = IOSetup

    def __init__(self, editor_ui, recorder, pipeline=None, io_setup=None):
        super().__init__(pipeline, io_setup)
        self.editor_ui = editor_ui
        self.recorder = recorder

    def get_recorder(self):
        return self.recorder

    def serialize_tree_position(self):
        return ()

    @recordedmethod
    def set_pipeline(self, new_pipeline: model.Pipeline):
        super().set_pipeline(new_pipeline)

        self.editor_ui.graph_view.set_pipeline(self.pipeline)

        if len(self.pipeline.steps) == 0:
            self.editor_ui.graph_view.display_dummy_graph_instance()
        else:
            self.editor_ui.graph_view.display_graph_instance(GraphInstance(self.pipeline.steps[0]))

        self.editor_ui.update_title()

    @recordedmethod
    def terminate_program(self):
        pass

    def dispatch_compilation_feedback(self, feedback):
        permanent_pipeline_id, *pipeline_feedback = feedback
        if self.pipeline.permanent_pipeline_id != permanent_pipeline_id:
            return
        self.pipeline.dispatch_compilation_feedback(pipeline_feedback)