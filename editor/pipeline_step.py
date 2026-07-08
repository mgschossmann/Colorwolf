from common import model
from editor import graph
from common.model.step import ActivationOperator
from editor.variable import Variable
from editor.graph_instance import GraphInstance

from editor.recorded_object import recordedmethod


class Step(model.Step, graph.Graph):
    def get_recorder(self):
        if self.pipeline is not None:
            return self.pipeline.get_recorder()

    def serialize_tree_position(self):
        return (*self.pipeline.serialize_tree_position(), "step", self.pipeline.steps.index(self))

    def set_error_condition(self, error_condition):
        if super().set_error_condition(error_condition):
            if self.pipeline is not None:
                self.pipeline.notify_treemodels_step_error_condition_changed(self)
            return True
        return False

    @recordedmethod(only_if_true=True)
    def set_name(self, name: str):
        if super().set_name(name):
            if self.pipeline is not None:
                self.pipeline.notify_treemodels_step_name_changed(self)
            return True
        return False

    @recordedmethod(only_if_true=True)
    def set_enabled(self, enabled: bool):
        if super().set_enabled(enabled):
            if self.pipeline is not None:
                self.pipeline.notify_treemodels_step_enabled_toggled(self)
            return True
        return False

    @recordedmethod(only_if_true=True, reference_parameters={"variable"})
    def set_activation_variable(self, variable: Variable | None):
        if super().set_activation_variable(variable):
            if self.pipeline is not None:
                self.pipeline.set_unsaved_changes(True)
            return True
        return False

    @recordedmethod(only_if_true=True)
    def set_activation_operator(self, activation_operator: ActivationOperator):
        if super().set_activation_operator(activation_operator):
            if self.pipeline is not None:
                self.pipeline.set_unsaved_changes(True)
            return True
        return False

    @recordedmethod(only_if_true=True)
    def set_comparison_value(self, value: float | int):
        if super().set_comparison_value(value):
            if self.pipeline is not None:
                self.pipeline.set_unsaved_changes(True)
            return True
        return False

    def dispatch_compilation_feedback(self, feedback):
        error_condition, node_feedback, node_instance_feedback, group_instance_feedback = feedback
        self.set_error_condition(error_condition)
        super().dispatch_compilation_feedback(node_feedback)
        super().dispatch_compilation_feedback_for_instance((node_instance_feedback, group_instance_feedback), GraphInstance(self))