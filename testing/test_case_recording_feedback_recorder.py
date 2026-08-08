from engine.feedback_recorder import FeedbackRecorder


class TestCaseRecordingFeedbackRecorder(FeedbackRecorder):
    def __init__(self, test_case_recorder, feedback_recorder):
        self.test_case_recorder = test_case_recorder
        self.feedback_recorder = feedback_recorder

    def record_compilation_feedback(self, compilation_feedback):
        self.test_case_recorder.record_compilation_feedback(compilation_feedback)
        self.feedback_recorder.record_compilation_feedback(compilation_feedback)

    def record_execution_feedback(self, feedback_buffers, time_measurements, monotonic_time):
        self.test_case_recorder.record_execution_feedback(feedback_buffers, time_measurements, monotonic_time)
        self.feedback_recorder.record_execution_feedback(feedback_buffers, time_measurements, monotonic_time)
