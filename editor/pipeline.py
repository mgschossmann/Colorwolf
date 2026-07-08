from common import model

from editor.pipeline_step import Step
from editor.group import Group
from editor.variable import Variable

from editor.recorded_object import RecordedObject, recordedmethod

class Pipeline(model.Pipeline, RecordedObject):
    step_type = Step
    group_type = Group
    variable_type = Variable

    def __init__(self, initial_steps=[]):
        super().__init__(initial_steps)

        self.steps_gtk_treemodels = []
        self.groups_gtk_treemodels = []

        self.filename = None
        self.unsaved_changes = False
        self.track_unsaved_changes = False

    def get_recorder(self):
        if self.model is not None:
            return self.model.get_recorder()

    def serialize_tree_position(self):
        return ("pipeline", )

    def set_unsaved_changes(self, unsaved_changes):
        if self.track_unsaved_changes:
            if self.unsaved_changes != unsaved_changes:
                self.unsaved_changes = unsaved_changes
                if self.model is not None:
                    self.model.editor_ui.update_title()

    def add_steps_treemodel(self, steps_treemodel):
        self.steps_gtk_treemodels.append(steps_treemodel)

    def remove_steps_treemodel(self, steps_treemodel):
        if steps_treemodel in self.steps_gtk_treemodels: 
            self.steps_gtk_treemodels.remove(steps_treemodel)

    def add_groups_treemodel(self, groups_treemodel):
        self.groups_gtk_treemodels.append(groups_treemodel)

    def remove_groups_treemodel(self, groups_treemodel):
        if groups_treemodel in self.groups_gtk_treemodels: 
            self.groups_gtk_treemodels.remove(groups_treemodel)

    def notify_treemodels_step_added(self, position):
        for treemodel in self.steps_gtk_treemodels:
            treemodel.notify_step_added(position)
        self.set_unsaved_changes(True)
    
    def notify_treemodels_step_removed(self, position):
        for treemodel in self.steps_gtk_treemodels:
            treemodel.notify_step_removed(position)
        self.set_unsaved_changes(True)

    def notify_treemodels_steps_reordered(self, indices):
        for treemodel in self.steps_gtk_treemodels:
            treemodel.notify_steps_reordered(indices)
        self.set_unsaved_changes(True)

    def notify_treemodels_step_name_changed(self, step):
        if step not in self.steps:
            return
        index = self.steps.index(step)

        for treemodel in self.steps_gtk_treemodels:
            treemodel.notify_step_modified(index)
        self.set_unsaved_changes(True)

    def notify_treemodels_step_enabled_toggled(self, step):
        if step not in self.steps:
            return
        index = self.steps.index(step)
        for treemodel in self.steps_gtk_treemodels:
            treemodel.notify_step_modified(index)
        self.set_unsaved_changes(True)

    def notify_treemodels_step_error_condition_changed(self, step):
        if step not in self.steps:
            return
        index = self.steps.index(step)
        for treemodel in self.steps_gtk_treemodels:
            treemodel.notify_step_modified(index)

    def notify_treemodels_group_added(self, position, show_group=True):
        for treemodel in self.groups_gtk_treemodels:
            treemodel.notify_group_added(position, show_group=show_group)
        self.set_unsaved_changes(True)
    
    def notify_treemodels_group_removed(self, position):
        for treemodel in self.groups_gtk_treemodels:
            treemodel.notify_group_removed(position)
        self.set_unsaved_changes(True)

    def notify_treemodels_groups_reordered(self, indices):
        for treemodel in self.groups_gtk_treemodels:
            treemodel.notify_groups_reordered(indices)
        self.set_unsaved_changes(True)

    def notify_treemodels_group_name_changed(self, group):
        if group not in self.groups:
            return
        index = self.groups.index(group)

        for treemodel in self.groups_gtk_treemodels:
            treemodel.notify_group_modified(index)
        self.set_unsaved_changes(True)

    def notify_treemodels_group_error_condition_changed(self, group):
        if group not in self.groups:
            return
        index = self.groups.index(group)
        for treemodel in self.groups_gtk_treemodels:
            treemodel.notify_group_modified(index)

    def add_existing_step(self, step, position=None):
        super().add_existing_step(step, position)
        if position is None:
            position = len(self.steps) - 1
        self.notify_treemodels_step_added(position)

    @recordedmethod
    def add_new_step(self, name: str, position: int | None = None):
        return super().add_new_step(name, position=position)

    @recordedmethod
    def duplicate_step(self, src_position: int, dst_position: int | None = None):
        return super().duplicate_step(src_position, dst_position=dst_position)

    @recordedmethod
    def remove_step(self, position: int):
        step = self.steps[position]
        for node in step.nodes:
            node.deregister_graph_instances_within_node_or_step(step)
        super().remove_step(position)
        self.notify_treemodels_step_removed(position)

    @recordedmethod
    def swap_steps(self, position1: int, position2: int):
        indices = super().swap_steps(position1, position2)
        self.notify_treemodels_steps_reordered(indices)
        return indices

    @recordedmethod
    def move_step(self, src_position: int, dest_position: int):
        indices = super().move_step(src_position, dest_position)
        self.notify_treemodels_steps_reordered(indices)
        return indices

    def add_existing_group(self, group, position=None, show_group=True):
        super().add_existing_group(group, position)
        if position is None:
            position = len(self.groups) - 1
        self.notify_treemodels_group_added(position, show_group=show_group)

    @recordedmethod
    def add_new_group(self, name: str, position: int | None = None):
        return super().add_new_group(name, position=position)

    @recordedmethod
    def duplicate_group(self, src_position: int, dst_position: int | None = None):
        return super().duplicate_group(src_position, dst_position=dst_position)

    @recordedmethod
    def remove_group(self, position: int):
        super().remove_group(position)
        self.notify_treemodels_group_removed(position)

    @recordedmethod
    def swap_groups(self, position1: int, position2: int):
        indices = super().swap_groups(position1, position2)
        self.notify_treemodels_groups_reordered(indices)
        return indices

    @recordedmethod
    def move_group(self, src_position: int, dest_position: int):
        indices = super().move_group(src_position, dest_position)
        self.notify_treemodels_groups_reordered(indices)
        return indices

    @recordedmethod
    def import_groups_from_pipeline(self, source: model.Pipeline):
        for group in source.groups:
            self.add_existing_group(group, show_group=False)

    @recordedmethod
    def add_variable(self, name: str, datatype_id: model.values.DatatypeId):
        var = super().add_variable(name, datatype_id)
        self.set_unsaved_changes(True)
        return var

    @recordedmethod(reference_parameters={"var"})
    def remove_variable(self, var: Variable):
        super().remove_variable(var)
        self.set_unsaved_changes(True)

    def dispatch_compilation_feedback(self, feedback):
        steps_feedback, groups_feedback = feedback
        steps_by_permanent_id = {step.permanent_step_id: step for step in self.steps}
        groups_by_permanent_id = {group.permanent_group_id: group for group in self.groups}

        for permanent_step_id, *step_feedback in steps_feedback:
            if permanent_step_id in steps_by_permanent_id:
                steps_by_permanent_id[permanent_step_id].dispatch_compilation_feedback(step_feedback)
        
        for permanent_group_id, *group_feedback in groups_feedback:
            if permanent_group_id in groups_by_permanent_id:
                groups_by_permanent_id[permanent_group_id].dispatch_compilation_feedback(group_feedback)

    @classmethod
    def load_from_file(cls, filename):
        pl = super().load_from_file(filename)
        if pl is not None:
            pl.track_unsaved_changes = True
            pl.filename = filename
        return pl

    def save_to_file(self, filename):
        if super().save_to_file(filename):
            self.set_unsaved_changes(False)
            return True
        return False
