import selectors
from common.pollable_queue import PollableQueue
from .model_player import ModelPlayer


class LocalQueueModelPlayer(ModelPlayer):
    def __init__(self, main_loop, model):
        super().__init__(main_loop, model)
        self.queue = PollableQueue()
        self.main_loop.sel.register(self.queue.fd, selectors.EVENT_READ, self.on_queue_fd)

    def on_queue_fd(self, fd, mask):
        for recorded_method_call in self.queue.get_all():
            #print(recorded_method_call)
            self.dispatch(*recorded_method_call)

    def close(self):
        self.queue.close()

    def __enter__(self):
        return self

    def __exit__(self, type, value, traceback):
        self.close()