from .base import BaseDriver


class ArtnetInputDriver(BaseDriver):
    default_settings = {
        "enabled": False,
        "path_prefix": "artnet",
        "host": "0.0.0.0",
        "port": 6454,
        "universes": {},
        "use_ipv6": False,
    }

    def __init__(self, io_setup, name, initial_settings=default_settings):
        super().__init__(io_setup, name, initial_settings)