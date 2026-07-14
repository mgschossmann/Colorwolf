from enum import IntEnum

from common.exceptions import FileReadingException


class DatatypeId(IntEnum):
    INTEGER = 1
    FLOAT = 2
    VARIABLE_REFERENCE = 4
    RGB_COLOR = 5
    BOOLEAN = 6
    EMPTY = 8
    EVENT = 9
    VECTOR_2D = 11
    VECTOR_3D = 12


type_ids_in_casting_preference_order = [
    DatatypeId.EMPTY,
    DatatypeId.BOOLEAN,
    DatatypeId.INTEGER,
    DatatypeId.FLOAT,
    DatatypeId.VARIABLE_REFERENCE,
    DatatypeId.RGB_COLOR,
    DatatypeId.VECTOR_2D,
    DatatypeId.VECTOR_3D,
    DatatypeId.EVENT
]

def type_id_can_cast_from(to_id, from_id):
    if to_id == from_id:
        return True
    if from_id == DatatypeId.EMPTY:
        return True
    if to_id == DatatypeId.EMPTY or to_id == DatatypeId.BOOLEAN or to_id == DatatypeId.EVENT or to_id == DatatypeId.VARIABLE_REFERENCE:
        return False
    if to_id in [DatatypeId.RGB_COLOR, DatatypeId.VECTOR_2D, DatatypeId.VECTOR_3D]:
        return type_id_can_cast_from(DatatypeId.FLOAT, from_id)
    if to_id == DatatypeId.FLOAT:
        return type_id_can_cast_from(DatatypeId.INTEGER, from_id)
    if to_id == DatatypeId.INTEGER:
        return type_id_can_cast_from(DatatypeId.BOOLEAN, from_id)

class BaseValue():
    def _description_has_entry(description, name, type):
        if name not in description.keys():
            return False

        return isinstance(description[name], type)


class NumberDatatype(BaseValue):
    supports_live = False       # subtypes do support live values, however


class Integer(NumberDatatype):
    name = "Integer"
    type_id = DatatypeId.INTEGER
    supports_live = True
    field_names = ["value"]
    defaults = [0]
    
    def __init__(self, value=0):
        value_64_bits = int(value) & ((1 << 64) - 1)
        if value_64_bits >= (1 << 63):
            self.value = value_64_bits - (1 << 64)
        else:
            self.value = value_64_bits

    def clone(self):
        return self.__class__(self.value)

    def equals(self, other):
        if not isinstance(other, NumberDatatype):
            return False
        return self.value == other.value

    @classmethod
    def from_description(cls, description, variables_map={}):
        if BaseValue._description_has_entry(description, "value", int):
            return cls(description["value"])
        raise FileReadingException("field 'value' missing or of wrong type when parsing datatype Integer")

    def generate_description(self):
        return {"value": self.value}


class Float(NumberDatatype):
    name = "Float"
    type_id = DatatypeId.FLOAT
    supports_live = True
    field_names = ["value"]
    defaults = [0.0]

    def __init__(self, value=0.0):
        self.value = float(value)

    def clone(self):
        return self.__class__(self.value)

    def equals(self, other):
        if not isinstance(other, NumberDatatype):
            return False
        return self.value == other.value

    @classmethod
    def from_description(cls, description, variables_map={}):
        if BaseValue._description_has_entry(description, "value", int):
            return cls(description["value"])
        if BaseValue._description_has_entry(description, "value", float):
            return cls(description["value"])
        if BaseValue._description_has_entry(description, "value", bool):
            return cls(description["value"])
        raise FileReadingException("field 'value' missing or of wrong type when parsing datatype Float")

    def generate_description(self):
        return {"value": self.value}


class VariableReference(BaseValue):
    name = "Variable Reference"
    type_id = DatatypeId.VARIABLE_REFERENCE
    supports_live = False
    
    def __init__(self, value=None):
        self._value = None
        self.value = value

    @property
    def value(self):
        return self._value

    @value.setter
    def value(self, v):
        if self._value is not None:
            self._value.unregister_reference(self)
        self._value = v
        if v is not None:
            v.register_reference(self)

    def clone(self):
        return self.__class__(self.value)

    def equals(self, other):
        if not isinstance(other, self.__class__):
            return False
        return self.value == other.value

    @classmethod
    def from_description(cls, description, variables_map={}):
        if BaseValue._description_has_entry(description, "value", type(None)):
            return cls()
        if BaseValue._description_has_entry(description, "value", int):
            if description["value"] in variables_map.keys():
                return cls(variables_map[description["value"]])
        raise FileReadingException("field 'value' missing or of wrong type or value when parsing datatype VariableReference")

    def generate_description(self):
        if self.value is None:
            return {"value": self.value}
        return {"value": self.value.variable_id}

    def __del__(self):
        self.value = None


class RGBColor(BaseValue):
    name = "RGB Color"
    type_id = DatatypeId.RGB_COLOR
    supports_live = True
    field_names = ["red", "green", "blue"]
    defaults = [0.0, 0.0, 0.0]
    
    def __init__(self, red=0.0, green=0.0, blue=0.0):
        self.red = float(red)
        self.green = float(green)
        self.blue = float(blue)

    def clone(self):
        return self.__class__(self.red, self.green, self.blue)

    def equals(self, other):
        if not isinstance(other, self.__class__):
            return False
        return self.red == other.red and self.green == other.green and self.blue == other.blue

    @classmethod
    def from_description(cls, description, variables_map={}):
        if not BaseValue._description_has_entry(description, "red", float):
            raise FileReadingException("field 'red' missing or of wrong type when parsing datatype RGBColor")
        if not BaseValue._description_has_entry(description, "green", float):
            raise FileReadingException("field 'green' missing or of wrong type when parsing datatype RGBColor")
        if not BaseValue._description_has_entry(description, "blue", float):
            raise FileReadingException("field 'blue' missing or of wrong type when parsing datatype RGBColor")
        return cls(description["red"], description["green"], description["blue"])

    def generate_description(self):
        return {"red": self.red, "green": self.green, "blue": self.blue}


class Boolean(NumberDatatype):
    name = "Boolean"
    type_id = DatatypeId.BOOLEAN
    supports_live = True
    field_names = ["value"]
    defaults = [False]

    def __init__(self, value=False):
        self.value = bool(value)

    def clone(self):
        return self.__class__(self.value)

    def equals(self, other):
        if not isinstance(other, NumberDatatype):
            return False
        return self.value == other.value

    @classmethod
    def from_description(cls, description, variables_map={}):
        if BaseValue._description_has_entry(description, "value", bool):
            return cls(description["value"])
        raise FileReadingException("field 'value' missing or of wrong type when parsing datatype Boolean")

    def generate_description(self):
        return {"value": self.value}


# special datatype that can be cast into every other datatype resulting in the datatype's zero value
class Empty(BaseValue):
    name = "Empty"
    type_id = DatatypeId.EMPTY
    supports_live = True
    field_names = []
    defaults = []

    def __init__(self):
        pass # does not store any data

    def clone(self):
        return self.__class__()

    def equals(self, other):
        if not isinstance(other, Empty):
            return False
        return True

    @classmethod
    def from_description(cls, description, variables_map={}):
        return cls()

    def generate_description(self):
        return {}


# special datatype that serves as a simplified implementation of the event subsystem
class Event(BaseValue):
    name = "Event"
    type_id = DatatypeId.EVENT
    supports_live = True
    field_names = ["count"]
    defaults = [0]

    def __init__(self, initial_count=0):
        self.count = initial_count

    def increment_counter(self, num_steps=1):
        self.count += num_steps

    def reset_counter(self, new_value=0):
        if self.count != new_value:
            self.count = new_value
            return True
        return False

    def clone(self):
        return self.__class__(self.count)

    def equals(self, other):
        return False

    @classmethod
    def from_description(cls, description, variables_map={}):
        return cls()

    def generate_description(self):
        return {}


class Vector2d(BaseValue):
    name = "2D Vector"
    type_id = DatatypeId.VECTOR_2D
    supports_live = True
    field_names = ["x", "y"]
    defaults = [0.0, 0.0]
    
    def __init__(self, x=0.0, y=0.0):
        self.x = float(x)
        self.y = float(y)

    def clone(self):
        return self.__class__(self.x, self.y)

    def equals(self, other):
        if not isinstance(other, self.__class__):
            return False
        return self.x == other.x and self.y == other.y

    @classmethod
    def from_description(cls, description, variables_map={}):
        if not BaseValue._description_has_entry(description, "x", float):
            raise FileReadingException("field 'x' missing or of wrong type when parsing datatype Vector2d")
        if not BaseValue._description_has_entry(description, "y", float):
            raise FileReadingException("field 'y' missing or of wrong type when parsing datatype Vector2d")
        return cls(description["x"], description["y"])

    def generate_description(self):
        return {"x": self.x, "y": self.y}


class Vector3d(BaseValue):
    name = "3D Vector"
    type_id = DatatypeId.VECTOR_3D
    supports_live = True
    field_names = ["x", "y", "z"]
    defaults = [0.0, 0.0, 0.0]
    
    def __init__(self, x=0.0, y=0.0, z=0.0):
        self.x = float(x)
        self.y = float(y)
        self.z = float(z)

    def clone(self):
        return self.__class__(self.x, self.y, self.z)

    def equals(self, other):
        if not isinstance(other, self.__class__):
            return False
        return self.x == other.x and self.y == other.y and self.z == other.z

    @classmethod
    def from_description(cls, description, variables_map={}):
        if not BaseValue._description_has_entry(description, "x", float):
            raise FileReadingException("field 'x' missing or of wrong type when parsing datatype Vector3d")
        if not BaseValue._description_has_entry(description, "y", float):
            raise FileReadingException("field 'y' missing or of wrong type when parsing datatype Vector3d")
        if not BaseValue._description_has_entry(description, "z", float):
            raise FileReadingException("field 'z' missing or of wrong type when parsing datatype Vector3d")
        return cls(description["x"], description["y"], description["z"])

    def generate_description(self):
        return {"x": self.x, "y": self.y, "z": self.z}

all_datatypes = [Integer, Float, Boolean, VariableReference, RGBColor, Empty, Event, Vector2d, Vector3d]

all_datatypes_by_id = {}
for t in all_datatypes:
    all_datatypes_by_id.update({t.type_id: t})
# treat the now removed datatypes 'Pyvary' and 'Time' as 'Float's
all_datatypes_by_id[3] = Float
all_datatypes_by_id[10] = Float