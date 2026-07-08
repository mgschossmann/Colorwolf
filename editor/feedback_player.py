from gi.repository import GLib
from common import util
from common.pollable_queue import PollableQueue

class FeedbackPlayer:
    def __init__(self):
        self.editor_ui = None
        self.queue = PollableQueue()

    def initialize(self, editor_ui):
        self.editor_ui = editor_ui
        self.source_identifier = GLib.unix_fd_add_full(GLib.PRIORITY_DEFAULT, self.queue.fd, GLib.IOCondition.IN, self.on_queue_fd, None)

    def on_queue_fd(self, _fd, _condition, _userdata):
        try:
            for msg_type, *feedback_message in self.queue.get_all():
                if msg_type == "compilation_feedback":
                    #print("compilation_feedback:", feedback_message)
                    self.editor_ui.model.dispatch_compilation_feedback(*feedback_message)
                    self.editor_ui.graph_view.update_static_displays()
                    self.editor_ui.graph_view.update_displayed_constness()
                elif msg_type == "execution_feedback":
                    feedback_buffers, time_measurements = feedback_message
                    #print("execution_feedback:", feedback_message)
                    self.editor_ui.graph_view.update_dynamic_displays(feedback_buffers)
                    self.editor_ui.provide_time_measurements(time_measurements)
        except BaseException:
            util.print_error_message("Error while dispatching feedback")
        return True
        
    def close(self):
        GLib.source_remove(self.source_identifier)
        self.queue.close()

    def __enter__(self):
        return self

    def __exit__(self, type, value, traceback):
        self.close()