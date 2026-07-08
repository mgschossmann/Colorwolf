class BaseDriver:
    default_settings = {
        "enabled": False
    }

    def __init__(self, io_setup, name, initial_settings=default_settings):
        self.io_setup = io_setup
        self.name = name
        self.settings = initial_settings
        self.enabled = False

    def initialize(self):
        self.apply_settings(self.settings)

    def apply_settings(self, settings):
        self.settings = settings
        self.enabled = settings["enabled"]