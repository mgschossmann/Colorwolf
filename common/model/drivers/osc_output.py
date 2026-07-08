from .base import BaseDriver


class OscOutputDriver(BaseDriver):
    default_settings = {
        "enabled": False,
        "host": "localhost",
        "port": 8080
    }

    def __init__(self, io_setup, name, initial_settings=default_settings):
        super().__init__(io_setup, name, initial_settings)