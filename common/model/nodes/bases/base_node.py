from common import mutable

from common import util

from common.exceptions import FileReadingException

from ...node_elements import NodeInput
from ...node_elements import NodeOutput
from ...node_elements import NodeState
from ...node_elements import NodeFeedback

class BaseNode():
    node_classname = "Base Node"
    deprecated = False
    all_node_classes_by_id = {}
    all_datatypes_by_id = {}
    node_input_class = NodeInput
    node_output_class = NodeOutput
    node_state_class = NodeState
    node_feedback_class = NodeFeedback

    def __init__(self, x, y, initialize=True):
        self.position = mutable.Position(x, y)
        self.title = mutable.Mutable(self.node_classname)
        self.permanent_node_id = None

        self.graph = None

        self.inputs = []
        self.outputs = []
        self.states = []
        self.feedbacks = []

        self.reset_permanent_input_ids()
        self.reset_permanent_output_ids()
        self.reset_permanent_feedback_ids()

        if initialize:
            self.initialize()

    def reset_permanent_input_ids(self):
        self.next_permanent_input_id = 0
        for input in self.inputs:
            input.permanent_input_id = self.get_next_permanent_input_id()

    def get_next_permanent_input_id(self):
        result = self.next_permanent_input_id
        self.next_permanent_input_id += 1
        return result

    def reset_permanent_output_ids(self):
        self.next_permanent_output_id = 0
        for output in self.outputs:
            output.permanent_output_id = self.get_next_permanent_output_id()

    def get_next_permanent_output_id(self):
        result = self.next_permanent_output_id
        self.next_permanent_output_id += 1
        return result

    def reset_permanent_feedback_ids(self):
        self.next_permanent_feedback_id = 0
        for feedback in self.feedbacks:
            feedback.permanent_feedback_id = self.get_next_permanent_feedback_id()

    def get_next_permanent_feedback_id(self):
        result = self.next_permanent_feedback_id
        self.next_permanent_feedback_id += 1
        return result

    @classmethod
    def is_group_instance_node(cls):
        return False

    @classmethod
    def is_group_input_node(cls):
        return False

    @classmethod
    def is_group_output_node(cls):
        return False

    def initialize(self):
        pass

    def set_graph(self, graph):
        self.graph = graph

    def set_position(self, position):
        if self.position.x != position.x or self.position.y != position.y:
            self.position = position
            return True
        return False

    def add_input(self, title, type_id, *args, position=None):
        if position is None:
            position = len(self.inputs)
        position = max(0, min(len(self.inputs), position))
        new_input = self.node_input_class(self, title, self.all_datatypes_by_id[type_id], *args)
        new_input.permanent_input_id = self.get_next_permanent_input_id()
        self.inputs.insert(position, new_input)

    def add_const_input(self, title, type_id, *args, position=None):
        if position is None:
            position = len(self.inputs)
        position = max(0, min(len(self.inputs), position))
        new_input = self.node_input_class(self, title, self.all_datatypes_by_id[type_id], *args, requires_const=True)
        new_input.permanent_input_id = self.get_next_permanent_input_id()
        self.inputs.insert(position, new_input)

    def remove_input(self, position):
        self.inputs.pop(position)
    
    def add_output(self, title, type_id, *args, position=None):
        if position is None:
            position = len(self.outputs)
        position = max(0, min(len(self.outputs), position))
        new_output = self.node_output_class(self, title, self.all_datatypes_by_id[type_id], *args)
        new_output.permanent_output_id = self.get_next_permanent_output_id()
        self.outputs.insert(position, new_output)

    def remove_output(self, position):
        self.outputs.pop(position)
    
    def add_state(self, title, type_id, *args, position=None, force_single=False):
        if position is None:
            position = len(self.states)
        position = max(0, min(len(self.states), position))
        new_state = self.node_state_class(self, title, self.all_datatypes_by_id[type_id], *args, force_single=force_single)
        self.states.insert(position, new_state)

    def remove_state(self, position):
        self.states.pop(position)
    
    def add_feedback(self, title, type_id, *args, position=None):
        if position is None:
            position = len(self.feedbacks)
        position = max(0, min(len(self.feedbacks), position))
        new_feedback = self.node_feedback_class(self, title, self.all_datatypes_by_id[type_id], *args)
        new_feedback.permanent_feedback_id = self.get_next_permanent_feedback_id()
        self.feedbacks.insert(position, new_feedback)

    def remove_feedback(self, position):
        self.feedbacks.pop(position)

    def reorder_ports(self, direction, indices):
        if direction == "inputs":
            ports = self.inputs
        elif direction == "outputs":
            ports = self.outputs
        else:
            raise ValueError("direction must be either 'inputs' or 'outputs'")

        ports[:] = [ports[i] for i in indices]

    def clone(self):
        if self.is_group_instance_node():
            new_node = self.__class__(self.group, self.position.x, self.position.y)
        else:
            new_node = self.__class__(self.position.x, self.position.y)
        new_node.title = self.title.clone()

        new_node.inputs = [i.clone(parent=new_node) for i in self.inputs]

        return new_node

    def deregister(self):
        pass

    def calculate_group_dependencies(self, dependencies):
        pass

    def generate_description(self, graph_nodes, node_filter=lambda n:True, node_id_mapping=None):
        if node_id_mapping is None:
            node_id_mapping = graph_nodes.index
        node_desc = {}

        node_desc.update({"node_id": node_id_mapping(self)})
        node_desc.update({"class_id": self.node_class_id})
        node_desc.update({"title": self.title.value})
        node_desc.update({"x": self.position.x})
        node_desc.update({"y": self.position.y})

        input_list = []

        node_desc.update({"inputs": input_list})

        for i in self.inputs:
            input_desc = {}
            input_list.append(input_desc)
            if i.connected and node_filter(i.source.parent):
                input_desc.update({"source_node": node_id_mapping(i.source.parent)})
                input_desc.update({"source_output": i.source.parent.outputs.index(i.source)})
            else:
                input_desc.update({"source_node": None}) 
                input_desc.update({"datatype_id": i._datatype.type_id})
                input_desc.update(i.value.generate_description())

        return node_desc

    @classmethod
    def from_description(cls, description, number_of_nodes, groups_map):
        if "node_id" not in description.keys():
            raise FileReadingException("key 'node_id' not found in node description")
        if "class_id" not in description.keys():
            raise FileReadingException("key 'class_id' not found in node description")
        if "title" not in description.keys():
            raise FileReadingException("key 'title' not found in node description")
        if "x" not in description.keys():
            raise FileReadingException("key 'x' not found in node description")
        if "y" not in description.keys():
            raise FileReadingException("key 'y' not found in node description")
        if "inputs" not in description.keys():
            raise FileReadingException("key 'inputs' not found in node description")


        if not isinstance(description["node_id"], int):
            raise FileReadingException("key 'node_id' in node description has wrong type")
        if not isinstance(description["class_id"], int):
            raise FileReadingException("key 'class_id' in node description has wrong type")
        if not isinstance(description["title"], str):
            raise FileReadingException("key 'title' in node description has wrong type")
        if not (isinstance(description["x"], float) or isinstance(description["x"], int)):
            raise FileReadingException("key 'x' in node description has wrong type")
        if not (isinstance(description["y"], float) or isinstance(description["y"], int)):
            raise FileReadingException("key 'y' in node description has wrong type")
        if not isinstance(description["inputs"], list):
            raise FileReadingException("key 'inputs' in node description has wrong type")

        if description["class_id"] not in cls.all_node_classes_by_id.keys():
            raise FileReadingException("invalid 'class_id' specified in node description")
        if description["node_id"] not in range(0, number_of_nodes):
            raise FileReadingException("invalid 'node_id' specified in node description")

        node_id = description["node_id"]
        class_id = description["class_id"]
        
        if cls.all_node_classes_by_id[class_id].is_group_instance_node():
            if "group_id" not in description.keys():
                raise FileReadingException("key 'group_id' not found in node description")
            if not isinstance(description["group_id"], int):
                raise FileReadingException("key 'group_id' in node description has wrong type")
            group_id = description["group_id"]
            if group_id not in range(0, len(groups_map)):
                raise FileReadingException("invalid 'group_id' specified in node description")
            node = cls.all_node_classes_by_id[class_id](groups_map[group_id], description["x"], description["y"])
        else:
            node = cls.all_node_classes_by_id[class_id](description["x"], description["y"])
        node.title = mutable.Mutable(description["title"])
        
        if node.__class__.deprecated:
            print(util.print_green(f"warning: pipeline uses deprecated node: {node.__class__.node_classname}"))
        return node, node_id

    def set_inputs_from_description(self, inputs_descriptions, nodes_list, variables_map):
        if len(inputs_descriptions) != len(self.inputs):
            raise FileReadingException("different number of inputs given for a node")
        for i in range(len(self.inputs)):
            if inputs_descriptions[i]["source_node"] is None:
                datatype = self.all_datatypes_by_id[inputs_descriptions[i]["datatype_id"]]
                value = datatype.from_description(inputs_descriptions[i], variables_map)

                if value is None:
                    raise FileReadingException("failure when parsing datatype")
                self.inputs[i].value = value
                self.inputs[i]._datatype = datatype
            else:
                self.inputs[i].connect(nodes_list[inputs_descriptions[i]["source_node"]].outputs[inputs_descriptions[i]["source_output"]])
