from gi.repository import GLib
from .feedback_player import FeedbackPlayer
from common import util
from common.pollable_queue import PollableQueue

class LocalQueueFeedbackPlayer(FeedbackPlayer):
    def __init__(self):
        super().__init__()
        self.queue = PollableQueue()

    def initialize(self, editor_ui):
        super().initialize(editor_ui)
        self.source_identifier = GLib.unix_fd_add_full(GLib.PRIORITY_DEFAULT, self.queue.fd, GLib.IOCondition.IN, self.on_queue_fd, None)

    def on_queue_fd(self, _fd, _condition, _userdata):
        try:
            for msg_type, *feedback_message in self.queue.get_all():
                if msg_type == "compilation_feedback":
                    self.dispatch_compilation_feedback(feedback_message)
                elif msg_type == "execution_feedback":
                    self.dispatch_execution_feedback(*feedback_message)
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