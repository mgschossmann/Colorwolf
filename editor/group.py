from common import model
from editor import graph

from editor.recorded_object import RecordedObject, recordedmethod


class GroupInput(model.GroupInput, RecordedObject):
    def get_recorder(self):
        return self.group.get_recorder()

    def serialize_tree_position(self):
        return (*self.group.serialize_tree_position(), "input", self.group.inputs.index(self))

    @recordedmethod(only_if_true=True)
    def set_name(self, name: str):
        if super().set_name(name):
            if self in self.group.inputs:
                self.group.notify_treemodels_port_modified("inputs", self.group.inputs.index(self))
            self.group.redraw()
            return True
        return False


class GroupOutput(model.GroupOutput, RecordedObject):
    def get_recorder(self):
        return self.group.get_recorder()

    def serialize_tree_position(self):
        return (*self.group.serialize_tree_position(), "output", self.group.outputs.index(self))

    @recordedmethod(only_if_true=True)
    def set_name(self, name: str):
        if super().set_name(name):
            if self in self.group.outputs:
                self.group.notify_treemodels_port_modified("outputs", self.group.outputs.index(self))
            self.group.redraw()
            return True
        return False


class Group(model.Group, graph.Graph):
    group_input_class = GroupInput
    group_output_class = GroupOutput

    def __init__(self, name=""):
        super().__init__(name)

        self.ports_gtk_treemodels = []
        self.error_condition = False

    def get_recorder(self):
        if self.pipeline is not None:
            return self.pipeline.get_recorder()

    def serialize_tree_position(self):
        return (*self.pipeline.serialize_tree_position(), "group", self.pipeline.groups.index(self))

    def set_error_condition(self, error_condition):
        if self.error_condition != error_condition:
            self.error_condition = error_condition
            if self.pipeline is not None:
                self.pipeline.notify_treemodels_group_error_condition_changed(self)
            return True
        return False

    def update_node_with_changed_ports(self, node):
        node.rebuild_iwidgets()

    @recordedmethod(only_if_true=True)
    def set_name(self, name: str):
        if super().set_name(name):
            if self.pipeline is not None:
                self.pipeline.notify_treemodels_group_name_changed(self)
            return True
        return False

    @recordedmethod(only_if_true=True)
    def set_menu_location(self, menu_location: list[str]):
        if super().set_menu_location(menu_location):
            if self.pipeline is not None:
                self.pipeline.set_unsaved_changes(True)
            return True
        return False

    @recordedmethod(only_if_true=True)
    def set_shown_in_menu(self, shown_in_menu: bool):
        if super().set_shown_in_menu(shown_in_menu):
            if self.pipeline is not None:
                self.pipeline.set_unsaved_changes(True)
            return True
        return False

    def add_existing_input(self, input, position=None):
        if position is None:
            position = len(self.inputs)
        super().add_existing_input(input, position=position)
        self.notify_treemodels_port_added("inputs", position)
        self.redraw(rebuild=True)

    def add_existing_output(self, output, position=None):
        if position is None:
            position = len(self.outputs)
        super().add_existing_output(output, position=position)
        self.notify_treemodels_port_added("outputs", position)
        self.redraw(rebuild=True)

    @recordedmethod
    def add_input(self, title: str, position: int | None = None):
        return super().add_input(title, position=position)

    @recordedmethod
    def add_output(self, title: str, position: int | None = None):
        return super().add_output(title, position=position)

    @recordedmethod
    def duplicate_port(self, direction: str, src_position: int, dst_position: int | None = None):
        return super().duplicate_port(direction, src_position, dst_position=dst_position)

    @recordedmethod
    def remove_input(self, index: str):
        super().remove_input(index)
        self.notify_treemodels_port_removed("inputs", index)
        self.redraw(rebuild=True)

    @recordedmethod
    def remove_output(self, index: str):
        super().remove_output(index)
        self.notify_treemodels_port_removed("outputs", index)
        self.redraw(rebuild=True)

    @recordedmethod
    def swap_ports(self, direction: str, position1: int, position2: int):
        return super().swap_ports(direction, position1, position2)

    @recordedmethod
    def move_port(self, direction: str, src_position: int, dest_position: int):
        return super().move_port(direction, src_position, dest_position)

    def _notify_ports_reordered(self, direction, indices):
        super()._notify_ports_reordered(direction, indices)
        self.notify_treemodels_ports_reordered(direction, indices)
        self.redraw(rebuild=True)

    def add_ports_treemodel(self, ports_treemodel):
        self.ports_gtk_treemodels.append(ports_treemodel)

    def remove_ports_treemodel(self, ports_treemodel):
        if ports_treemodel in self.ports_gtk_treemodels: 
            self.ports_gtk_treemodels.remove(ports_treemodel)

    def notify_treemodels_port_added(self, direction, index):
        for treemodel in self.ports_gtk_treemodels:
            treemodel.notify_port_added(direction, index)
        if self.pipeline is not None:
            self.pipeline.set_unsaved_changes(True)

    def notify_treemodels_port_removed(self, direction, index):
        for treemodel in self.ports_gtk_treemodels:
            treemodel.notify_port_removed(direction, index)
        if self.pipeline is not None:
            self.pipeline.set_unsaved_changes(True)

    def notify_treemodels_port_modified(self, direction, index):
        for treemodel in self.ports_gtk_treemodels:
            treemodel.notify_port_modified(direction, index)
        if self.pipeline is not None:
            self.pipeline.set_unsaved_changes(True)

    def notify_treemodels_ports_reordered(self, direction, indices):
        for treemodel in self.ports_gtk_treemodels:
            treemodel.notify_ports_reordered(direction, indices)
        if self.pipeline is not None:
            self.pipeline.set_unsaved_changes(True)

    def deregister_graph_instances_within_node_or_step(self, node):
        for n in self.nodes:
            n.deregister_graph_instances_within_node_or_step(node)

    def dispatch_compilation_feedback(self, feedback):
        error_condition, node_feedback = feedback
        self.set_error_condition(error_condition)
        super().dispatch_compilation_feedback(node_feedback)