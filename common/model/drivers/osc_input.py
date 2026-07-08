from .base import BaseDriver


class OscInputDriver(BaseDriver):
    default_settings = {
        "enabled": False,
        "host": "localhost",
        "port": 3819
    }

    def __init__(self, io_setup, name, initial_settings=default_settings):
        super().__init__(io_setup, name, initial_settings)