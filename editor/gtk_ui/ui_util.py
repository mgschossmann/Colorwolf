from gi.repository import Gdk

def get_pointer_position(widget):
    seat = widget.get_display().get_default_seat()
    _window, x, y, _mask = widget.get_window().get_device_position(seat.get_pointer())

    _, x_root, y_root = widget.get_window().get_origin()
    x_root += x
    y_root += y

    return x, y, x_root, y_root

def fake_click_event(drawing_area):
    event = Gdk.EventButton()
    event.da = drawing_area
    x, y, x_root, y_root = get_pointer_position(drawing_area)
    event.x = x
    event.y = y
    event.x_root = x_root
    event.y_root = y_root
    event.button = 1

    return event
