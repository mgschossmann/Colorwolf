import json
from common import util

from .step import Step
from .group import Group
from .variable import Variable

from common.exceptions import FileReadingException

class Pipeline():
    step_type = Step
    group_type = Group
    variable_type = Variable

    def __init__(self, initial_steps=[], model=None):
        self.variables = []
        self.steps = initial_steps[:]
        for step in self.steps:
            step.set_pipeline(self)

        self.groups = []
        self.model = model
        self.permanent_pipeline_id = None

        self._next_variable_id = 0

        self.reset_permanent_step_ids()
        self.reset_permanent_group_ids()

    def reset_permanent_step_ids(self):
        self.next_permanent_step_id = 0
        for step in self.steps:
            step.permanent_step_id = self.get_next_permanent_step_id()

    def get_next_permanent_step_id(self):
        result = self.next_permanent_step_id
        self.next_permanent_step_id += 1
        return result

    def reset_permanent_group_ids(self):
        self.next_permanent_group_id = 0
        for group in self.groups:
            group.permanent_group_id = self.get_next_permanent_group_id()

    def get_next_permanent_group_id(self):
        result = self.next_permanent_group_id
        self.next_permanent_group_id += 1
        return result

    def add_existing_step(self, step, position=None):
        if position is None:
            position = len(self.steps)
        position = max(0, min(len(self.steps), position))
        self.steps.insert(position, step)
        step.set_pipeline(self)
        step.permanent_step_id = self.get_next_permanent_step_id()

    def add_new_step(self, name, position=None):
        step = self.step_type(name=name)
        self.add_existing_step(step, position)
        return step
        
    def duplicate_step(self, src_position, dst_position=None):
        original_step = self.steps[src_position]
        new_step = original_step.clone()
        if dst_position is None:
            dst_position = src_position+1
        self.add_existing_step(new_step, dst_position)
        return new_step

    def remove_step(self, position):
        self.steps.pop(position).deregister()

    def swap_steps(self, position1, position2):
        indices = list(range(len(self.steps)))

        position1 = max(0, min(len(self.steps)-1, position1))
        position2 = max(0, min(len(self.steps)-1, position2))

        if position1 == position2:
            return

        position1, position2 = (position1, position2) if position1 < position2 else (position2, position1)

        step2 = self.steps.pop(position2)
        step1 = self.steps.pop(position1)

        self.steps.insert(position1, step2)
        self.steps.insert(position2, step1)
        
        indices[position1] = position2
        indices[position2] = position1
        return indices

    def move_step(self, src_position, dest_position):
        indices = list(range(len(self.steps)))

        src_position = max(0, min(len(self.steps)-1, src_position))
        step = self.steps[src_position]
        
        self.steps.insert(dest_position, step)
        indices.insert(dest_position, src_position)
        
        if src_position < dest_position:
            self.steps.pop(src_position)
            indices.pop(src_position)
        else:
            self.steps.pop(src_position+1)
            indices.pop(src_position+1)
        return indices

    def add_existing_group(self, group, position=None):
        if position is None:
            position = len(self.groups)
        position = max(0, min(len(self.groups), position))
        self.groups.insert(position, group)
        group.set_pipeline(self)
        group.permanent_group_id = self.get_next_permanent_group_id()

    def add_new_group(self, name, position=None):
        group = self.group_type(name=name)
        group.add_input("input #1")
        group.add_input("input #2")

        group.add_output("output #1")
        group.add_output("output #2")

        self.add_existing_group(group, position)
        return group
        
    def duplicate_group(self, src_position, dst_position=None):
        original_group = self.groups[src_position]
        new_group = original_group.clone()
        if dst_position is None:
            dst_position = src_position+1
        self.add_existing_group(new_group, dst_position)
        return new_group

    def remove_group(self, position):
        group = self.groups[position]
        for node in group.instancing_nodes[:]:
            node.graph.delete_node(node)
        self.groups.pop(position).deregister()

    def swap_groups(self, position1, position2):
        indices = list(range(len(self.groups)))

        position1 = max(0, min(len(self.groups)-1, position1))
        position2 = max(0, min(len(self.groups)-1, position2))

        if position1 == position2:
            return

        position1, position2 = (position1, position2) if position1 < position2 else (position2, position1)

        group2 = self.groups.pop(position2)
        group1 = self.groups.pop(position1)

        self.groups.insert(position1, group2)
        self.groups.insert(position2, group1)
        
        indices[position1] = position2
        indices[position2] = position1
        return indices

    def move_group(self, src_position, dest_position):
        indices = list(range(len(self.groups)))

        src_position = max(0, min(len(self.groups)-1, src_position))
        group = self.groups[src_position]
        
        self.groups.insert(dest_position, group)
        indices.insert(dest_position, src_position)
        
        if src_position < dest_position:
            self.groups.pop(src_position)
            indices.pop(src_position)
        else:
            self.groups.pop(src_position+1)
            indices.pop(src_position+1)
        return indices

    def import_groups_from_pipeline(self, source):
        for group in source.groups:
            self.add_existing_group(group)

    def add_variable(self, name, datatype_id):
        var = self.variable_type(name, datatype_id, self, self._next_variable_id)
        self._next_variable_id += 1
        self.variables.append(var)
        self.generate_variable_ids()
        return var

    def remove_variable(self, var):
        self.variables.remove(var)
        for reference in var.references.copy():
            reference.value = None
        self.generate_variable_ids()
    
    def generate_variable_ids(self):
        i = 0
        for i, var in enumerate(self.variables):
            var.variable_id = i
        self._next_variable_id = i+1

    def clone(self):
        return self.__class__.from_description(self.generate_description())

    @classmethod
    def from_description(cls, description):
        if "variables" not in description.keys():
            raise FileReadingException("key 'variables' not found in pipeline description")
        if "steps" not in description.keys():
            raise FileReadingException("key 'steps' not found in pipeline description")
        if "groups" not in description.keys():
            raise FileReadingException("key 'groups' not found in pipeline description")

        if not isinstance(description["variables"], list):
            raise FileReadingException("key 'variables' in node description has wrong type")
        if not isinstance(description["steps"], list):
            raise FileReadingException("key 'steps' in node description has wrong type")
        if not isinstance(description["groups"], list):
            raise FileReadingException("key 'groups' in node description has wrong type")
        
        variables_descs = description["variables"]
        step_descs = description["steps"]
        group_descs = description["groups"]

        new_pipeline = cls()

        for variables_desc in variables_descs:
            var = cls.variable_type.from_description(variables_desc, new_pipeline)
            if var is None:
                return
            new_pipeline.variables.append(var)

        variables_map = {v.variable_id: v for v in new_pipeline.variables}
        if len(variables_map) != len(new_pipeline.variables):
            return
        
        for group_desc in group_descs:
            group = cls.group_type.from_description(group_desc, variables_map)
            if group is None:
                return
            new_pipeline.groups.append(group)
            group.set_pipeline(new_pipeline)

        for step_desc in step_descs:
            step = cls.step_type.from_description(step_desc, variables_map)
            if step is None:
                return
            new_pipeline.steps.append(step)
            step.set_pipeline(new_pipeline)

        for group_desc, group in zip(group_descs, new_pipeline.groups):
            group.append_nodes_from_description(group_desc, variables_map, new_pipeline.groups)
        for step_desc, step in zip(step_descs, new_pipeline.steps):
            step.append_nodes_from_description(step_desc, variables_map, new_pipeline.groups)

        new_pipeline.reset_permanent_step_ids()
        new_pipeline.reset_permanent_group_ids()
        return new_pipeline

    def generate_description(self):
        pipeline_desc = {}
        variables_descs = []
        step_descs = []
        group_descs = []

        self.generate_variable_ids()

        pipeline_desc.update({"variables": variables_descs})
        pipeline_desc.update({"steps": step_descs})
        pipeline_desc.update({"groups": group_descs})

        for var in self.variables:
            variables_descs.append(var.generate_description())

        for step in self.steps:
            step_descs.append(step.generate_description())

        for group in self.groups:
            group_descs.append(group.generate_description())

        return pipeline_desc

    @classmethod
    def load_from_file(cls, filename):
        pipeline_description = None
        try:
            f = open(filename, "r")
            pipeline_description = json.load(f)
            f.close()
        except Exception:
            print("Error when reading file: " + filename+"\n\n")
            return None

        with util.PrintException("Error when parsing file: " + filename):
            pl = cls.from_description(pipeline_description)
            return pl
        return None # in case there was an exception

    def save_to_file(self, filename):
        try:
            pipeline_desc = self.generate_description()
            with open(filename, "w") as out_f:
                json.dump(pipeline_desc, out_f, indent="  ")
                print("saved pipeline to " + filename+"\n\n")
                out_f.close()
            return True
        except IOError:
            print("error writing to " + filename+"\n\n")
            return False
