from common import model
from editor.recorded_object import RecordedObject, recordedmethod


class BaseDriver(model.drivers.BaseDriver, RecordedObject):
    def get_recorder(self):
        return self.io_setup.get_recorder()

    def serialize_tree_position(self):
        return (*self.io_setup.serialize_tree_position(), self.name, )

    @recordedmethod
    def apply_settings(self, settings: dict):
        super().apply_settings(settings)