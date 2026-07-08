# this class passes feedback from the main loop (like redraw requests) to the ui

from gi.repository import GLib

class UIFeedbackChannel():
    def execute_in_ui_thread(func):
        def do_func(*args, **kwargs):
            def action():
                func(*args, **kwargs)
            GLib.idle_add(action)
        return do_func

    def __init__(self, editor_ui):
        self.editor_ui = editor_ui