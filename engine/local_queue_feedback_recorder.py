from .feedback_recorder import FeedbackRecorder


class LocalQueueFeedbackRecorder(FeedbackRecorder):
    def __init__(self, queue):
        self.queue = queue

    def record_compilation_feedback(self, compilation_feedback):
        self.queue.put(("compilation_feedback", compilation_feedback))

    def record_execution_feedback(self, feedback_buffers, time_measurements, monotonic_time):
        self.queue.put(("execution_feedback", feedback_buffers, time_measurements))
