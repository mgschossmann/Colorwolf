from common import mutable

from common.exceptions import FileReadingException

from .graph import Graph
from .values import DatatypeId
from . import nodes
from . import values


class GroupInput():
    def __init__(self, group, title):
        self.group = group
        self.title = mutable.Mutable(title)

    def set_name(self, new_title):
        if new_title != self.title.value:
            self.title.value = new_title
            return True
        return False

    def get_requires_const(self):
        own_index = self.group.inputs.index(self)

        for node in self.group.nodes:
            if node.is_group_input_node():
                output = node.outputs[own_index]
                for dependent_node in self.group.nodes:
                    for input in dependent_node.inputs:
                        if input.connected and input.source == output:
                            if input.requires_const:
                                return True
        return False

    def get_static_datatype(self):
        own_index = self.group.inputs.index(self)

        requested_datatype_ids = []

        for node in self.group.nodes:
            if isinstance(node, nodes.GroupInputNode):
                output = node.outputs[own_index]
                for dependent_node in self.group.nodes:
                    for i, input in enumerate(dependent_node.inputs):
                        if input.connected and input.source == output:
                            if dependent_node.is_group_instance_node():
                                type_id = dependent_node.group.inputs[i].get_static_datatype()
                            else:
                                type_id = input._datatype.type_id
                            if type_id not in requested_datatype_ids:
                                requested_datatype_ids.append(type_id)

        if len(requested_datatype_ids) == 0:
            return DatatypeId.FLOAT

        for input_datatype_id in values.type_ids_in_casting_preference_order[::-1]:
            all_can_cast = True
            for requested_datatype_id in requested_datatype_ids:
                if not values.type_id_can_cast_from(requested_datatype_id, input_datatype_id):
                    all_can_cast = False
            if all_can_cast:
                return input_datatype_id

        print("warning: group input cannot be satisfied: mutliple, incompatible datatypes requested")
        return DatatypeId.FLOAT

    def get_value_args(self):
        return []

    @classmethod
    def from_description(cls, description, group):
        if "title" not in description.keys():
            raise FileReadingException("key 'title' not found in group input description")

        if not isinstance(description["title"], str):
            raise FileReadingException("key 'title' in group input description has wrong type")

        return cls(group, description["title"])

    def generate_description(self):
        return {"title": self.title.value}


class GroupOutput():
    def __init__(self, group, title):
        self.group = group
        self.title = mutable.Mutable(title)

    def set_name(self, new_title):
        if new_title != self.title.value:
            self.title.value = new_title
            return True
        return False

    def get_default_output_datatype(self):
        return DatatypeId.FLOAT

    @classmethod
    def from_description(cls, description, group):
        if "title" not in description.keys():
            raise FileReadingException("key 'title' not found in group output description")

        if not isinstance(description["title"], str):
            raise FileReadingException("key 'title' in group output description has wrong type")

        return cls(group, description["title"])

    def generate_description(self):
        return {"title": self.title.value}


class Group(Graph):
    group_input_class = GroupInput
    group_output_class = GroupOutput

    def __init__(self, name=""):
        super().__init__()
        self.name = mutable.Mutable(name)
        self.permanent_group_id = None

        self.inputs = []
        self.outputs = []

        self.instancing_nodes = []

        self.menu_location = []
        self.shown_in_menu = True

        self.instances_with_errors = set()

    def is_group(self):
        return True

    def set_name(self, name):
        if name != self.name.value:
            self.name.value = name
            return True
        return False

    def set_menu_location(self, menu_location):
        if self.menu_location != menu_location:
            self.menu_location = menu_location
            return True
        return False

    def set_shown_in_menu(self, shown_in_menu):
        if self.shown_in_menu != shown_in_menu:
            self.shown_in_menu = shown_in_menu
            return True
        return False

    def _get_container(self, direction):
        if direction == "inputs":
            return self.inputs
        elif direction == "outputs":
            return self.outputs
        else:
            raise ValueError("direction must be either 'inputs' or 'outputs'")

    def add_existing_input(self, input, position=None):
        if position is None:
            position = len(self.inputs)
        position = max(0, min(len(self.inputs), position))
        self.inputs.insert(position, input)

        for node in self.nodes:
            if node.is_group_input_node():
                node.add_output("", DatatypeId.FLOAT, position=position)
                node.outputs[position].title = self.inputs[position].title      # link titles
                self.update_node_with_changed_ports(node)

        for instancing_node in self.instancing_nodes:
            instancing_node.notify_input_added(position)

    def add_existing_output(self, output, position=None):
        if position is None:
            position = len(self.outputs)
        position = max(0, min(len(self.outputs), position))
        self.outputs.insert(position, output)

        for node in self.nodes:
            if node.is_group_output_node():
                node.add_input("", DatatypeId.FLOAT, 0, position=position)
                node.inputs[position].title = self.outputs[position].title      # link titles
                self.update_node_with_changed_ports(node)

        for instancing_node in self.instancing_nodes:
            instancing_node.notify_output_added(position)

    def add_input(self, title, position=None):
        new_input = self.__class__.group_input_class(self, title)
        self.add_existing_input(new_input, position)
        return new_input

    def add_output(self, title, position=None):
        new_output = self.__class__.group_output_class(self, title)
        self.add_existing_output(new_output, position)
        return new_output

    def add_input_from_description(self, input_desc, position=None):
        new_input = self.__class__.group_input_class.from_description(input_desc, self)
        self.add_existing_input(new_input, position)
        return new_input

    def add_output_from_description(self, output_desc, position=None):
        new_output = self.__class__.group_output_class.from_description(output_desc, self)
        self.add_existing_output(new_output, position)
        return new_output

    def duplicate_port(self, direction, src_position, dst_position=None):
        container = self._get_container(direction)

        original_port = container[src_position]
        new_port = original_port.__class__(original_port.group, original_port.title.value)
        if dst_position is None:
            dst_position = src_position+1
        if direction == "inputs":
            self.add_existing_input(new_port, dst_position)
        elif direction == "outputs":
            self.add_existing_output(new_port, dst_position)
        else:
            raise ValueError("direction must be either 'inputs' or 'outputs'")
        return new_port

    def remove_input(self, index):
        self.inputs.pop(index)

        for node in self.nodes:
            if node.is_group_input_node():
                for dependent_node in self.nodes:
                    for input in dependent_node.inputs:
                        if input.connected and input.source == node.outputs[index]:
                            input.set_static()
                node.remove_output(index)
                self.update_node_with_changed_ports(node)

        for instancing_node in self.instancing_nodes:
            instancing_node.notify_input_removed(index)

    def remove_output(self, index):
        self.outputs.pop(index)

        for instancing_node in self.instancing_nodes:
            instancing_node.notify_output_removed(index)

        for node in self.nodes:
            if node.is_group_output_node():
                node.remove_input(index)
                self.update_node_with_changed_ports(node)

    def _notify_ports_reordered(self, direction, indices):
        for instancing_node in self.instancing_nodes:
            instancing_node.notify_ports_reordered(direction, indices)

        if direction == "inputs":
            for node in self.nodes:
                if node.is_group_input_node():
                    node.reorder_ports("outputs", indices)
                    self.update_node_with_changed_ports(node)
        else:
            for node in self.nodes:
                if node.is_group_output_node():
                    node.reorder_ports("inputs", indices)
                    self.update_node_with_changed_ports(node)

    def swap_ports(self, direction, position1, position2):
        container = self._get_container(direction)

        indices = list(range(len(container)))

        position1 = max(0, min(len(container)-1, position1))
        position2 = max(0, min(len(container)-1, position2))

        if position1 == position2:
            return

        position1, position2 = (position1, position2) if position1 < position2 else (position2, position1)

        port2 = container.pop(position2)
        port1 = container.pop(position1)

        container.insert(position1, port2)
        container.insert(position2, port1)
        
        indices[position1] = position2
        indices[position2] = position1

        self._notify_ports_reordered(direction, indices)

    def move_port(self, direction, src_position, dest_position):
        container = self._get_container(direction)

        indices = list(range(len(container)))

        src_position = max(0, min(len(container)-1, src_position))
        port = container[src_position]
        
        container.insert(dest_position, port)
        indices.insert(dest_position, src_position)
        
        if src_position < dest_position:
            container.pop(src_position)
            indices.pop(src_position)
        else:
            container.pop(src_position+1)
            indices.pop(src_position+1)

        self._notify_ports_reordered(direction, indices)

    def replace_with(self, replacement_group):
        # Note: users of this function have to ensure that they
        # do not create recursive inlining
        assert self.pipeline == replacement_group.pipeline
        assert len(self.inputs) == len(replacement_group.inputs)
        assert len(self.outputs) == len(replacement_group.outputs)

        for instancing_node in self.instancing_nodes[:]:
            instancing_node.replace_group(replacement_group)

        assert len(self.instancing_nodes) == 0

    @classmethod
    def from_description(cls, description, variables_map):

        if "name" not in description.keys():
            raise FileReadingException("key 'name' not found in group description")
        if "inputs" not in description.keys():
            raise FileReadingException("key 'inputs' not found in group description")
        if "outputs" not in description.keys():
            raise FileReadingException("key 'outputs' not found in group description")

        shown_in_menu = False
        if "shown_in_menu" in description.keys():
            shown_in_menu = description["shown_in_menu"]

        menu_location = []
        if "menu_location" in description.keys():
            menu_location = description["menu_location"]

        if not isinstance(description["name"], str):
            raise FileReadingException("key 'name' in group description has wrong type")
        if not isinstance(description["inputs"], list):
            raise FileReadingException("key 'inputs' in group description has wrong type")
        if not isinstance(description["outputs"], list):
            raise FileReadingException("key 'outputs' in group description has wrong type")
        if not isinstance(shown_in_menu, bool):
            raise FileReadingException("key 'shown_in_menu' in group description has wrong type")
        if not isinstance(menu_location, list):
            raise FileReadingException("key 'menu_location' in group description has wrong type")
        for category in menu_location:
            if not isinstance(category, str):
                raise FileReadingException("key member of 'menu_location' in group description has wrong type")

        new_group = super().from_description(description, variables_map)

        new_group.name.value = description["name"]
        new_group.shown_in_menu = shown_in_menu
        new_group.menu_location = menu_location

        for input_desc in description["inputs"]:
            new_group.add_input_from_description(input_desc)
        for output_desc in description["outputs"]:
            new_group.add_output_from_description(output_desc)
                    
        return new_group

    def generate_description(self, *args, **kwargs):
        group_desc = super().generate_description(*args, **kwargs)

        input_descs = [i.generate_description() for i in self.inputs]
        output_descs = [i.generate_description() for i in self.outputs]

        group_desc.update({
            "name" : self.name.value,
            "inputs": input_descs,
            "outputs": output_descs,
            "shown_in_menu": self.shown_in_menu,
            "menu_location": self.menu_location
        })
        
        return group_desc
