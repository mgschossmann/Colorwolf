from common import model
from engine import graph

from engine.replayed_object import ReplayedObject, replayedmethod


class GroupInput(model.GroupInput, ReplayedObject):
    @replayedmethod
    def set_name(self, name: str):
        return super().set_name(name)


class GroupOutput(model.GroupOutput, ReplayedObject):
    @replayedmethod
    def set_name(self, name: str):
        return super().set_name(name)


class Group(model.Group, graph.Graph):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.error_condition = False
        self.reset_cached_compilation_feedback()

    group_input_class = GroupInput
    group_output_class = GroupOutput

    def resolve_tree_path(self, tree_path):
        if len(tree_path) >= 2 and tree_path[0] == "input":
            index = int(tree_path[1])
            return self.inputs[index].resolve_tree_path(tree_path[2:])
        if len(tree_path) >= 2 and tree_path[0] == "output":
            index = int(tree_path[1])
            return self.outputs[index].resolve_tree_path(tree_path[2:])
        return super().resolve_tree_path(tree_path)

    def update_node_with_changed_ports(self, node):
        node.generate_and_link_functions()
    
    @replayedmethod
    def set_name(self, name: str):
        return super().set_name(name)

    @replayedmethod
    def set_menu_location(self, menu_location: list[str]):
        return super().set_menu_location(menu_location)

    @replayedmethod
    def set_shown_in_menu(self, shown_in_menu: bool):
        return super().set_shown_in_menu(shown_in_menu)

    @replayedmethod
    def add_input(self, title: str, position: int | None = None):
        return super().add_input(title, position=position)

    @replayedmethod
    def add_output(self, title: str, position: int | None = None):
        return super().add_output(title, position=position)

    @replayedmethod
    def duplicate_port(self, direction: str, src_position: int, dst_position: int | None = None):
        return super().duplicate_port(direction, src_position, dst_position=dst_position)

    @replayedmethod
    def remove_input(self, index: str):
        super().remove_input(index)

    @replayedmethod
    def remove_output(self, index: str):
        super().remove_output(index)

    @replayedmethod
    def swap_ports(self, direction: str, position1: int, position2: int):
        return super().swap_ports(direction, position1, position2)

    @replayedmethod
    def move_port(self, direction: str, src_position: int, dest_position: int):
        return super().move_port(direction, src_position, dest_position)

    def on_topological_sorting_invalidated(self):
        for instancing_node in self.instancing_nodes:
            instancing_node.graph.invalidate_function()
            instancing_node.generate_and_link_functions()

    def on_static_inputs_invalidated(self, start_node):
        for instancing_node in self.instancing_nodes:
            instancing_node.graph.invalidate_static_inputs()

    def _update_error_condition(self):
        self.instances_with_errors = {
            instance for instance in self.instances_with_errors
            if instance in self.instances and instance.error_condition
        }
        new_error_condition = len(self.instances_with_errors) > 0
        if self.error_condition != new_error_condition:
            self.error_condition = new_error_condition
            self.pipeline.invalidate_compilation_feedback()
            return True
        return False

    def register_instance_with_error(self, instance):
        self.instances_with_errors.add(instance)
        self._update_error_condition()

    def deregister_instance_with_error(self, instance):
        self.instances_with_errors.remove(instance)
        self._update_error_condition()

    def reset_cached_compilation_feedback(self):
        self.cached_compilation_error_feedback = None

    def collect_compilation_feedback(self):
        graph_compilation_feedback = super().collect_compilation_feedback()

        error_feedback = (self.error_condition, )
        if error_feedback == self.cached_compilation_error_feedback:
            errors_unchanged = True
        else:
            errors_unchanged = False
            self.cached_compilation_error_feedback = error_feedback

        if graph_compilation_feedback is None and errors_unchanged:
            return None
        if graph_compilation_feedback is None:
            graph_compilation_feedback = ([], )
        return (self.permanent_group_id, *error_feedback, *graph_compilation_feedback)