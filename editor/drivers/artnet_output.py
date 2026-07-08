from .base import BaseDriver

from common import model


class ArtnetOutputDriver(BaseDriver, model.drivers.ArtnetOutputDriver):
    pass