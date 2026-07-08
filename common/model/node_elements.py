from common import mutable

class NodeInput():
    # datatype specifies the datatype that will be provided by the iwidget
    def __init__(self, parent, title, datatype, *args, requires_const=False):
        self.title = mutable.Mutable(title)
        self._datatype = datatype
        self.value_args = args
        self.value = datatype(*args)
        self.connected = False
        self.source = None
        self.connection = None
        self.connection_hidden = False
        self.parent = parent
        self.requires_const = requires_const
        self.permanent_input_id = None

        self.recursive = False

        self.function_sinks = []

    def clone(self, parent=None):
        if parent is None:
            parent = self.parent
        new_input = self.__class__(parent, self.title.value, self._datatype, *self.value_args, requires_const=self.requires_const)
        new_input.connected = self.connected
        new_input.source = self.source
        new_input.value = self.value.clone()
        
        return new_input
    
    def set_static(self):
        self.connected = False
        self.connection = None
        self.source = None
    
    def set_static_value(self, new_value, temporary=False):
        self.value = new_value

    def increment_event_counter(self, graph_instance):
        pass

    def connect(self, source):
        self.source = source
        self.connected = True

class NodeOutput():
    def __init__(self, parent, title, datatype):
        self.title = mutable.Mutable(title)
        self._datatype = datatype
        self.parent = parent
        self.permanent_output_id = None

        self.function_source = None

    def clone(self, parent=None):
        if parent is None:
            parent = self.parent
        new_output = self.__class__(parent, self.title.value, self._datatype)

        return new_output

class NodeState():
    def __init__(self, parent, title, datatype, *args, force_single=False):
        self.title = mutable.Mutable(title)
        self.parent = parent
        self._datatype = datatype
        self.value_args = args
        self.force_single = force_single

    def clone(self, parent=None):
        if parent is None:
            parent = self.parent
        new_state = self.__class__(parent, self.title.value, self._datatype, *self.value_args, force_single=self.force_single)

        return new_state


class NodeFeedback():
    def __init__(self, parent, title, datatype):
        self.title = mutable.Mutable(title)
        self._datatype = datatype
        self.parent = parent
        self.permanent_feedback_id = None

    def clone(self, parent=None):
        if parent is None:
            parent = self.parent
        new_feedback = self.__class__(parent, self.title.value, self._datatype)

        return new_feedback