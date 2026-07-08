from .base import BaseDriver


class ArtnetOutputDriver(BaseDriver):
    default_settings = {
        "enabled": False,
        "path": "universe",
        "host": "localhost",
        "port": 6454,
        "artnet_universe": 0,
        "use_ipv6": False,
        "use_broadcast": False
    }

    def __init__(self, io_setup, name, initial_settings=default_settings):
        super().__init__(io_setup, name, initial_settings)