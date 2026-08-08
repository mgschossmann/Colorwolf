class FeedbackPlayer:
    def __init__(self):
        self.editor_ui = None

    def initialize(self, editor_ui):
        self.editor_ui = editor_ui

    def dispatch_compilation_feedback(self, compilation_feedback):
        self.editor_ui.model.dispatch_compilation_feedback(*compilation_feedback)
        self.editor_ui.graph_view.update_static_displays()
        self.editor_ui.graph_view.update_displayed_constness()

    def dispatch_execution_feedback(self, feedback_buffers, time_measurements):
        self.editor_ui.graph_view.update_dynamic_displays(feedback_buffers)
        self.editor_ui.provide_time_measurements(time_measurements)