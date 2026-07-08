from common import model

from editor.recorded_object import RecordedObject, recordedmethod


class Variable(model.Variable, RecordedObject):
    def get_recorder(self):
        if self.pipeline is not None:
            return self.pipeline.get_recorder()

    def serialize_tree_position(self):
        return (*self.pipeline.serialize_tree_position(), "variable", self.pipeline.variables.index(self))

    @recordedmethod(only_if_true=True)
    def set_name(self, name: str):
        if super().set_name(name):
            self.pipeline.set_unsaved_changes(True)
            for reference in self.references:
                reference.notify_name_changed()
            return True
        return False

    @recordedmethod(only_if_true=True)
    def set_datatype(self, datatype_id: model.values.DatatypeId):
        if super().set_datatype(datatype_id):
            self.pipeline.set_unsaved_changes(True)
            return True
        return False

    @recordedmethod(only_if_true=True)
    def set_length(self, length: int):
        if super().set_length(length):
            self.pipeline.set_unsaved_changes(True)
            return True
        return False

    @recordedmethod(only_if_true=True)
    def set_input_path(self, input_path: str):
        if super().set_input_path(input_path):
            self.pipeline.set_unsaved_changes(True)
            return True
        return False

    @recordedmethod(only_if_true=True)
    def set_output_path(self, output_path: str):
        if super().set_output_path(output_path):
            self.pipeline.set_unsaved_changes(True)
            return True
        return False
