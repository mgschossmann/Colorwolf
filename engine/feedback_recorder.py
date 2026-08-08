from abc import ABC, abstractmethod

class FeedbackRecorder(ABC):
    @abstractmethod
    def record_compilation_feedback(self, compilation_feedback):
        pass

    @abstractmethod
    def record_execution_feedback(self, feedback_buffers, time_measurements, monotonic_time):
        pass
