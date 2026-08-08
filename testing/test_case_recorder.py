class TestCaseRecorder:
    def __init__(self):
        self.events = []

    def record_compilation_feedback(self, compilation_feedback):
        self.events.append(("compilation_feedback", compilation_feedback))

    def record_execution_feedback(self, feedback_buffers, time_measurements, monotonic_time):
        self.events.append(("execution_feedback", feedback_buffers, monotonic_time))

    def record_model_change(self, name, tree_path, *arguments):
        self.events.append(("model_change", name, tree_path, *arguments))

    def __enter__(self):
        return self

    def __exit__(self, type, value, traceback):
        pass