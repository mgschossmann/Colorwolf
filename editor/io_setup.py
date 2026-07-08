from common import model
from editor import drivers

from editor.recorded_object import RecordedObject

class IOSetup(model.IOSetup, RecordedObject):
    drivers_module = drivers

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def get_recorder(self):
        if self.model is not None:
            return self.model.get_recorder()

    def serialize_tree_position(self):
        return ("io_setup", )