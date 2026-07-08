import weakref

from common import mutable
from . import values

class Variable():
    all_datatypes_by_id = values.all_datatypes_by_id

    def __init__(self, name, datatype_id, pipeline, variable_id, input_path="", output_path="", length=1):
        self.name = mutable.Mutable(name)
        self.datatype_id = datatype_id
        self.pipeline = pipeline
        self.variable_id = variable_id
        self.input_path = input_path
        self.output_path = output_path
        self.length = length

        self.references = weakref.WeakSet()

    @property
    def datatype(self):
        return self.all_datatypes_by_id[self.datatype_id]

    def set_name(self, name):
        if self.name.value != name:
            self.name.value = name
            return True
        return False

    def set_datatype(self, datatype_id):
        if self.datatype_id != datatype_id:
            self.datatype_id = datatype_id
            return True
        return False

    def set_length(self, length):
        if self.length != length:
            self.length = length
            return True
        return False

    def set_input_path(self, input_path):
        if self.input_path != input_path:
            self.input_path = input_path
            return True
        return False

    def set_output_path(self, output_path):
        if self.output_path != output_path:
            self.output_path = output_path
            return True
        return False

    def register_reference(self, reference):
        self.references.add(reference)

    def unregister_reference(self, reference):
        if reference in self.references:
            self.references.remove(reference)

    @classmethod
    def from_description(cls, var_desc, pipeline):
        if not isinstance(var_desc, dict):
            return
        
        if "name" not in var_desc.keys():
            return
        if "variable_id" not in var_desc.keys():
            return
        if "datatype_id" not in var_desc.keys():
            return

        if not isinstance(var_desc["name"], str):
            return
        if not isinstance(var_desc["variable_id"], int):
            return
        if not isinstance(var_desc["datatype_id"], int):
            return

        input_path = ""
        output_path = ""
        length = 1

        if "input_path" in var_desc.keys():
            if not isinstance(var_desc["input_path"], str):
                return
            input_path = var_desc["input_path"]
        elif "osc_input" in var_desc.keys():
            if not isinstance(var_desc["osc_input"], str):
                return
            input_path = var_desc["osc_input"]

        if "output_path" in var_desc.keys():
            if not isinstance(var_desc["output_path"], str):
                return
            output_path = var_desc["output_path"]
        elif "osc_output" in var_desc.keys():
            if not isinstance(var_desc["osc_output"], str):
                return
            output_path = var_desc["osc_output"]

        if "length" in var_desc.keys():
            if not isinstance(var_desc["length"], int):
                return
            length = var_desc["length"]
        elif "amount" in var_desc.keys(): # for compatibility with older pipelines
            if not isinstance(var_desc["amount"], int):
                return
            length = var_desc["amount"]

        name = var_desc["name"]
        variable_id = var_desc["variable_id"]
        datatype_id = var_desc["datatype_id"]

        if datatype_id not in cls.all_datatypes_by_id.keys():
            return

        datatype_id = values.DatatypeId(datatype_id)

        return cls(name, datatype_id, pipeline, variable_id, input_path, output_path, length)


    def generate_description(self):
        var_desc = {
            "name" : self.name.value,
            "variable_id" : self.variable_id,
            "datatype_id" : self.datatype_id
        }

        if self.input_path != "":
            var_desc.update({"input_path" : self.input_path})

        if self.output_path != "":
            var_desc.update({"output_path" : self.output_path})

        if self.length != 1:
            var_desc.update({"length" : self.length})

        return var_desc
