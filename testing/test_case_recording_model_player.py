from engine.local_queue_model_player import LocalQueueModelPlayer


class TestCaseRecordingModelPlayer(LocalQueueModelPlayer):
    def __init__(self, test_case_recorder, main_loop, model):
        super().__init__(main_loop, model)
        self.test_case_recorder = test_case_recorder

    def dispatch(self, name, tree_path, *arguments):
        super().dispatch(name, tree_path, *arguments)
        self.test_case_recorder.record_model_change(name, tree_path, *arguments)