from .base import BaseDriver


class VumeterInputDriver(BaseDriver):
    default_settings = {
        "enabled": False,
        "path": "vumeter",
        "num_channels": 2,
        "softness": 1.0
    }

    def __init__(self, io_setup, name, initial_settings=default_settings):
        super().__init__(io_setup, name, initial_settings)