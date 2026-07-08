class ArisingConnection:
    def __init__(self, direction, iwidget, pixel_pos, to_disconnect):
        self.direction = direction
        self.iwidget = iwidget
        self.to_disconnect = to_disconnect
        self.pixel_pos = pixel_pos
