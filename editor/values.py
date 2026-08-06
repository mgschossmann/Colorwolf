from common import model


class BaseValue:
    @classmethod
    def from_feedback_buffer(cls, bases, feedback_buffer, multiplicity):
        assert len(bases) == len(cls.double_buffer_members)
        return [
            cls(*(feedback_buffer[is_double][base+i] for is_double, base in zip(cls.double_buffer_members, bases))) 
            for i in range(multiplicity)
        ]


class Integer(BaseValue, model.values.Integer):
    double_buffer_members = [False]

    def __str__(self):
        return str(self.value)


class Float(BaseValue, model.values.Float):
    double_buffer_members = [True]

    def __str__(self):
        return f"{self.value:#.4g}"


class Boolean(BaseValue, model.values.Boolean):
    double_buffer_members = [False]

    def __str__(self):
        return str(self.value)


class VariableReference(BaseValue, model.values.VariableReference):
    def __init__(self, *args, **kwargs):
        self.notify_name_changed = lambda: None
        super().__init__(*args, **kwargs)

    def __str__(self):
        if self.value is None:
            return ""
        else:
            return "'" + self.value.name.value + "'"


class RGBColor(BaseValue, model.values.RGBColor):
    double_buffer_members = [True, True, True]

    def __str__(self):
        return f"({self.red:#.2g}, {self.green:#.2g}, {self.blue:#.2g})"


class Empty(BaseValue, model.values.Empty):
    double_buffer_members = []

    def __str__(self):
        return ""


class Event(BaseValue, model.values.Event):
    double_buffer_members = [False]

    def __str__(self):
        return ""


class Vector2d(BaseValue, model.values.Vector2d):
    double_buffer_members = [True, True]

    def __str__(self):
        return f"({self.x:#.3g}, {self.y:#.3g})"


class Vector3d(BaseValue, model.values.Vector3d):
    double_buffer_members = [True, True, True]

    def __str__(self):
        return f"({self.x:#.3g}, {self.y:#.3g}, {self.z:#.3g})"


all_datatypes = [Integer, Float, Boolean, VariableReference, RGBColor, Empty, Event, Vector2d, Vector3d]

runtime_datatypes = [Integer, Float, Boolean, RGBColor, Event, Vector2d, Vector3d]

name_to_runtime_datatype_id = {d.name:d.type_id for d in runtime_datatypes}

all_datatypes_by_id = {}
for t in all_datatypes:
    all_datatypes_by_id.update({t.type_id: t})
# treat the now removed datatypes 'Pyvary' and 'Time' as 'Float's
all_datatypes_by_id[3] = Float
all_datatypes_by_id[10] = Float

__all__ = [
    "Boolean",
    "Empty",
    "Event",
    "Float",
    "Integer",
    "RGBColor",
    "VariableReference",
    "Vector2d",
    "Vector3d",
    "all_datatypes_by_id",
    "name_to_runtime_datatype_id",
    "runtime_datatypes"
]