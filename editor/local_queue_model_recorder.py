from .model_recorder import ModelRecorder

class LocalQueueModelRecorder(ModelRecorder):
    def __init__(self, queue):
        super().__init__()
        self.queue = queue

    def notify_about_method_call(self, name, position, args):
        self.queue.put((name, position, *args))