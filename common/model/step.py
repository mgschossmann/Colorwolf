import enum

from common import mutable

from common.exceptions import FileReadingException

from .graph import Graph

class ActivationOperator(enum.IntEnum):
    EQUAL = 0
    NOT_EQUAL = 1
    LESS = 2
    GREATER = 3
    LESS_EQUAL = 4
    GREATER_EQUAL = 5

    IS_TRUE = 0
    IS_FALSE = 1

class Step(Graph):
    def __init__(self, name=""):
        super().__init__()

        self.name = mutable.Mutable(name)
        self.enabled = True
        self.activation_variable = self.all_datatypes.VariableReference()
        self.activation_operator = ActivationOperator.IS_TRUE
        self.comparison_value = None
        self.permanent_step_id = None

        self.feedbacks = None
        self.states = None

        self.error_condition = False

    def is_step(self):
        return True

    def set_error_condition(self, error_condition):
        if error_condition != self.error_condition:
            self.error_condition = error_condition
            return True
        return False

    def set_name(self, name):
        if name != self.name.value:
            self.name.value = name
            return True
        return False

    def set_enabled(self, enabled):
        if self.enabled != enabled:
            self.enabled = enabled
            return True
        return False

    def set_activation_variable(self, activation_variable):
        if self.activation_variable.value != activation_variable:
            self.activation_variable.value = activation_variable
            return True
        return False

    def set_activation_operator(self, activation_operator):
        if self.activation_operator != activation_operator:
            self.activation_operator = activation_operator
            return True
        return False

    def set_comparison_value(self, value):
        if self.comparison_value != value:
            self.comparison_value = value
            return True
        return False

    @classmethod
    def from_description(cls, description, variables_map):
        new_step = super().from_description(description, variables_map)

        if "name" not in description.keys():
            raise FileReadingException("key 'name' not found in step description")
        if "enabled" not in description.keys():
            raise FileReadingException("key 'enabled' not found in step description")
        if "active_if" not in description.keys():
            raise FileReadingException("key 'active_if' not found in step description")

        if not isinstance(description["name"], str):
            raise FileReadingException("key 'name' in step description has wrong type")
        if not isinstance(description["enabled"], bool):
            raise FileReadingException("key 'enabled' in step description has wrong type")

        if "activation_operator" in description.keys():
            if not isinstance(description["activation_operator"], int):
                raise FileReadingException("key 'activation_operator' in step description has wrong type")
            try:
                new_step.activation_operator = ActivationOperator(description["activation_operator"])
            except ValueError as e:
                raise FileReadingException("key 'activation_operator' in step description has wrong value") from e

        if "comparison_value" in description.keys():
            if description["comparison_value"] is not None and not (isinstance(description["comparison_value"], float) or isinstance(description["comparison_value"], int)):
                raise FileReadingException("key 'comparison_value' in step description has wrong type")
            new_step.comparison_value = description["comparison_value"]


        new_step.name.value = description["name"]
        new_step.enabled = description["enabled"]
        new_step.activation_variable = cls.all_datatypes.VariableReference.from_description(description["active_if"], variables_map)
                    
        return new_step

    def generate_description(self, *args, **kwargs):
        step_desc = super().generate_description(*args, **kwargs)

        step_desc.update({
            "name" : self.name.value,
            "enabled" : self.enabled,
            "active_if": self.activation_variable.generate_description(),
        })

        if self.activation_variable.value is not None:
            step_desc["activation_operator"] = self.activation_operator

        if self.comparison_value is not None:
            step_desc["comparison_value"] = self.comparison_value
        
        return step_desc