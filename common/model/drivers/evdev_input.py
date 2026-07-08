from .base import BaseDriver


class EvdevInputDriver(BaseDriver):
    default_settings = {
        "enabled": False,
        "devices": {}
    }

    def __init__(self, io_setup, name, initial_settings=default_settings):
        super().__init__(io_setup, name, initial_settings)