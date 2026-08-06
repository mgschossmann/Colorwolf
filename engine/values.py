import engine.io_drivers.osc as osc

from functools import partial

from engine.nsvm_backend import nsvm
from engine.nsvm_backend.live_values import VariableValue
from engine.nsvm_backend.live_values import StorageValue
from engine.nsvm_backend.live_values import FeedbackValue
from engine.nsvm_backend.live_values import WorkingValueBundle
from engine.nsvm_backend.live_values import ConstantValueBundle
from engine.nsvm_backend.live_values import VariableValueBundle
from engine.nsvm_backend.live_values import StorageValueBundle
from engine.nsvm_backend.live_values import FeedbackValueBundle


from common import model


def build_reflexive_casting_closure(datatypes):
    for datatype in datatypes:
        datatype.register_cast_from(datatype, lambda value: value.clone(), lambda prog, b: b)

def build_transitive_casting_closure(datatypes):
        
    total_new_casts = 0
    
    for datatype in datatypes:
        datatype.new_casts_from = datatype._casts_from.copy()
        datatype.new_nsvm_casts_from = datatype._nsvm_casts_from.copy()
        total_new_casts += len(datatype.new_casts_from)


    while total_new_casts != 0:
        total_new_casts = 0

        for datatype in datatypes:
            datatype.last_casts_from = datatype.new_casts_from.copy()
            datatype.last_nsvm_casts_from = datatype.new_nsvm_casts_from.copy()

        for datatype in datatypes:
            for castable_datatype in datatype.last_casts_from.keys():
                for indirectly_castable_datatype in castable_datatype._casts_from.keys():
                    if (indirectly_castable_datatype not in datatype._casts_from and
                        indirectly_castable_datatype not in datatype.last_casts_from
                    ):
                        if indirectly_castable_datatype in datatype.new_casts_from:
                            print("warning: ambigious transitive casts possible")

                        func1 = castable_datatype._casts_from[indirectly_castable_datatype]
                        func2 = datatype.last_casts_from[castable_datatype]

                        nsvm_func1 = castable_datatype._nsvm_casts_from[indirectly_castable_datatype]
                        nsvm_func2 = datatype.last_nsvm_casts_from[castable_datatype]

                        def new_cast_func(value, func1=func1, func2=func2):
                            temporary = func1(value)
                            new_value = func2(temporary)
                            return new_value

                        def new_nsvm_cast_func(context, value, func1=nsvm_func1, func2=nsvm_func2):
                            temporary = func1(context, value)
                            new_value = func2(context, temporary)
                            return new_value

                        # print(f"registering indirect cast function from {indirectly_castable_datatype.name} to {datatype.name}")
                        datatype.new_casts_from.update({indirectly_castable_datatype: new_cast_func})
                        datatype.new_nsvm_casts_from.update({indirectly_castable_datatype: new_nsvm_cast_func})
                        total_new_casts += 1

            datatype._casts_from.update(datatype.last_casts_from)
            datatype._nsvm_casts_from.update(datatype.last_nsvm_casts_from)

    for datatype in datatypes:
        del datatype.new_casts_from
        del datatype.last_casts_from

        del datatype.new_nsvm_casts_from
        del datatype.last_nsvm_casts_from

            


class BaseValue(model.values.BaseValue):
    @staticmethod
    def from_osc_message(message):
        return None

    @staticmethod
    def array_from_osc_message(message, length):
        return None

    def generate_osc_arguments(self):
        return []

    @staticmethod
    def generate_osc_arguments_from_array(array):
        arguments = []
        for element in array:
             arguments += element.generate_osc_arguments()
        return arguments

    def generate_osc_message(self, address):
        return osc.Message(address, self.generate_osc_arguments())

    @staticmethod
    def generate_osc_message_from_array(array, address):
        arguments = BaseValue.generate_osc_arguments_from_array(array)
        return osc.Message(address, arguments)

    def _decode_osc_number_arg(argument):
        if argument.typeTag in ["i", "f", "T", "F"]:
            return True, argument.value

        if argument.typeTag in ["s"]:
            success = False
            
            try:
                value = int(argument.value)
                success = True
            except ValueError:
                value = None

            if success:
                return True, value

            try:
                value = Float(argument.value)
                success = True
            except ValueError:
                value = None

            if success:
                return True, value

            try:
                value = bool(argument.value)
                success = True
            except ValueError:
                value = None

            if success:
                return True, value

        return False, value

    @classmethod
    def register_cast_from(cls, datatype, cast_function, nsvm_cast_function):
        cls._casts_from.update({datatype: cast_function})
        cls._nsvm_casts_from.update({datatype: nsvm_cast_function})
        # print(f"cast function from {datatype.name} to {cls.name} registered")

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        cls._casts_from = {}
        cls._nsvm_casts_from = {}
        if cls.supports_live:
            cls.wbundle = staticmethod(partial(WorkingValueBundle, cls))
            cls.cbundle = staticmethod(partial(ConstantValueBundle, cls))
            cls.vbundle = staticmethod(partial(VariableValueBundle, cls))
            cls.sbundle = staticmethod(partial(StorageValueBundle, cls))
            cls.fbundle = staticmethod(partial(FeedbackValueBundle, cls))

    @classmethod
    def can_cast_from(cls, other_datatype):
        return other_datatype in cls._casts_from.keys()

    @classmethod
    def cast_function_from(cls, other_datatype):
        return cls._casts_from[other_datatype]

    @classmethod
    def nsvm_cast_function_from(cls, other_datatype):
        return cls._nsvm_casts_from[other_datatype]

    def load_as_nsvm_constant(self, prog):
        assert self.supports_live

        values = [
            prog.load_single_constant(nsvm_datatype, getattr(self, field_name))
            for nsvm_datatype, field_name
            in zip(self.nsvm_datatypes, self.field_names)
        ]
        return self.wbundle(*values)

    @classmethod
    def load_array_as_nsvm_constant(cls, prog, array):
        assert cls.supports_live

        for element in array:
            assert isinstance(element, cls)

        values = [
            prog.load_constant_array(nsvm_datatype, [getattr(el, field_name) for el in array])
            for nsvm_datatype, field_name
            in zip(cls.nsvm_datatypes, cls.field_names)
        ]
        return cls.wbundle(*values)

    def _gen_create_bundle(ValueType, BundleType):
        @classmethod
        def create_bundle(cls, prog, length):
            assert cls.supports_live

            values = [
                ValueType(prog, nsvm_datatype, length)
                for nsvm_datatype
                in cls.nsvm_datatypes
            ]
            return BundleType(cls, *values)
        return create_bundle

    create_vbundle = _gen_create_bundle(VariableValue, VariableValueBundle)
    create_sbundle = _gen_create_bundle(StorageValue, StorageValueBundle)
    create_fbundle = _gen_create_bundle(FeedbackValue, FeedbackValueBundle)


class NumberDatatype(BaseValue, model.values.NumberDatatype):
    @staticmethod
    def _decode_osc_singlenumber_message(message):
        if len(message.arguments) != 1:
            return False, None

        arg1 = message.arguments[0]

        return BaseValue._decode_osc_number_arg(arg1)
    
    @staticmethod
    def _decode_osc_singlenumber_message_as_array(message, length):
        if len(message.arguments) != length:
            return False, None

        result = [0]*length

        for i in range(length):
            success, value = BaseValue._decode_osc_number_arg(message.arguments[i])
            if not success:
                return False, None
            result[i] = value

        return True, result


class Integer(NumberDatatype, model.values.Integer):
    nsvm_datatypes = [nsvm.INT]

    @staticmethod
    def from_osc_message(message):
        success, value = NumberDatatype._decode_osc_singlenumber_message(message)

        if success:
            return Integer(value)
        return None

    @staticmethod
    def array_from_osc_message(message, length):
        success, values = NumberDatatype._decode_osc_singlenumber_message_as_array(message, length)

        if success:
            return [Integer(value) for value in values]
        return None

    def generate_osc_arguments(self):
        return [osc.datatypes.Int32(self.value)]


class Float(NumberDatatype, model.values.Float):
    nsvm_datatypes = [nsvm.DOUBLE]

    @staticmethod
    def from_osc_message(message):
        success, value = NumberDatatype._decode_osc_singlenumber_message(message)

        if success:
            return Float(value)
        return None

    @staticmethod
    def array_from_osc_message(message, length):
        success, values = NumberDatatype._decode_osc_singlenumber_message_as_array(message, length)

        if success:
            return [Float(value) for value in values]
        return None

    def generate_osc_arguments(self):
        return [osc.datatypes.Float32(self.value)]


class VariableReference(BaseValue, model.values.VariableReference):
    pass


class RGBColor(BaseValue, model.values.RGBColor):
    nsvm_datatypes = [nsvm.DOUBLE, nsvm.DOUBLE, nsvm.DOUBLE]

    def _from_osc_message_helper(arg0, arg1, arg2):
        success, value = BaseValue._decode_osc_number_arg(arg0)
        if not success:
            return None
        red = value

        success, value = BaseValue._decode_osc_number_arg(arg1)
        if not success:
            return None
        green = value

        success, value = BaseValue._decode_osc_number_arg(arg2)
        if not success:
            return None
        blue = value

        return RGBColor(red, green, blue)

    @staticmethod
    def from_osc_message(message):
        if len(message.arguments) != 3:
            return None

        return RGBColor._from_osc_message_helper(
            message.arguments[0],
            message.arguments[1],
            message.arguments[2]
        )

    @staticmethod
    def array_from_osc_message(message, length):
        if len(message.arguments) != 3*length:
            return None

        result = [0]*length

        for i in range(length):
            new_value = RGBColor._from_osc_message_helper(
                message.arguments[3*i],
                message.arguments[3*i+1],
                message.arguments[3*i+2]
            )
            
            if new_value is None:
                return None
            
            result[i] = new_value
        
        return result

    def generate_osc_arguments(self):
        return [osc.datatypes.Float32(self.red), osc.datatypes.Float32(self.green), osc.datatypes.Float32(self.blue)]


class Boolean(NumberDatatype, model.values.Boolean):
    nsvm_datatypes = [nsvm.INT]

    @staticmethod
    def from_osc_message(message):
        success, value = NumberDatatype._decode_osc_singlenumber_message(message)

        if success:
            return Boolean(value)
        return None

    @staticmethod
    def array_from_osc_message(message, length):
        success, values = NumberDatatype._decode_osc_singlenumber_message_as_array(message, length)

        if success:
            return [Boolean(value) for value in values]
        return None

    def generate_osc_arguments(self):
        return [osc.datatypes.Boolean(self.value)]


# special datatype that can be cast into every other datatype resulting in the datatype's zero value
class Empty(BaseValue, model.values.Empty):
    nsvm_datatypes = []


# special datatype that serves as a simplified implementation of the event subsystem
class Event(BaseValue, model.values.Event):
    nsvm_datatypes = [nsvm.INT]

    def generate_osc_arguments(self):
        return [osc.datatypes.Int32(self.count)]


class Vector2d(BaseValue, model.values.Vector2d):
    nsvm_datatypes = [nsvm.DOUBLE, nsvm.DOUBLE]

    def _from_osc_message_helper(arg0, arg1):
        success, value = BaseValue._decode_osc_number_arg(arg0)
        if not success:
            return None
        x = value

        success, value = BaseValue._decode_osc_number_arg(arg1)
        if not success:
            return None
        y = value

        return Vector2d(x, y)

    @staticmethod
    def from_osc_message(message):
        if len(message.arguments) != 2:
            return None

        return Vector2d._from_osc_message_helper(
            message.arguments[0],
            message.arguments[1]
        )

    @staticmethod
    def array_from_osc_message(message, length):
        if len(message.arguments) != 2*length:
            return None

        result = [0]*length

        for i in range(length):
            new_value = Vector2d._from_osc_message_helper(
                message.arguments[2*i],
                message.arguments[2*i+1]
            )
            
            if new_value is None:
                return None
            
            result[i] = new_value
        
        return result

    def generate_osc_arguments(self):
        return [osc.datatypes.Float32(self.x), osc.datatypes.Float32(self.y)]


class Vector3d(BaseValue, model.values.Vector3d):
    nsvm_datatypes = [nsvm.DOUBLE, nsvm.DOUBLE, nsvm.DOUBLE]

    def _from_osc_message_helper(arg0, arg1, arg2):
        success, value = BaseValue._decode_osc_number_arg(arg0)
        if not success:
            return None
        x = value

        success, value = BaseValue._decode_osc_number_arg(arg1)
        if not success:
            return None
        y = value

        success, value = BaseValue._decode_osc_number_arg(arg2)
        if not success:
            return None
        z = value

        return Vector3d(x, y, z)

    @staticmethod
    def from_osc_message(message):
        if len(message.arguments) != 3:
            return None

        return Vector3d._from_osc_message_helper(
            message.arguments[0],
            message.arguments[1],
            message.arguments[2]
        )

    @staticmethod
    def array_from_osc_message(message, length):
        if len(message.arguments) != 3*length:
            return None

        result = [0]*length

        for i in range(length):
            new_value = Vector3d._from_osc_message_helper(
                message.arguments[3*i],
                message.arguments[3*i+1],
                message.arguments[3*i+2]
            )
            
            if new_value is None:
                return None
            
            result[i] = new_value
        
        return result

    def generate_osc_arguments(self):
        return [osc.datatypes.Float32(self.x), osc.datatypes.Float32(self.y), osc.datatypes.Float32(self.z)]


# ----------------------------------- casts -----------------------------------

Integer.register_cast_from(Boolean, lambda value: Integer(value.value), lambda prog, b: Integer.wbundle(b.value))

# Integer -> Float is theoretically not lossless for very large integers
Float.register_cast_from(Integer, lambda value: Float(value.value), lambda prog, b: Float.wbundle(prog.intToDouble(b.value)))
#Float.register_cast_from(Boolean, lambda value: Float(value.value)) # not necessary because of transitivity

RGBColor.register_cast_from(Integer,
    lambda value: RGBColor(value.value, value.value, value.value),
    lambda prog, b: RGBColor.wbundle(*[prog.intToDouble(b.value)]*3)
)
RGBColor.register_cast_from(Float,
    lambda value: RGBColor(value.value, value.value, value.value),
    lambda prog, b: RGBColor.wbundle(b.value, b.value, b.value)
)

Vector2d.register_cast_from(Integer,
    lambda value: Vector2d(value.value, value.value),
    lambda prog, b: Vector2d.wbundle(*[prog.intToDouble(b.value)]*2)
)
Vector2d.register_cast_from(Float,
    lambda value: Vector2d(value.value, value.value),
    lambda prog, b: Vector2d.wbundle(b.value, b.value)
)

Vector3d.register_cast_from(Integer,
    lambda value: Vector3d(value.value, value.value, value.value),
    lambda prog, b: Vector3d.wbundle(*[prog.intToDouble(b.value)]*3)
)
Vector3d.register_cast_from(Float,
    lambda value: Vector3d(value.value, value.value, value.value),
    lambda prog, b: Vector3d.wbundle(b.value, b.value, b.value)
)

# --------------------------------- end casts ---------------------------------



all_datatypes = [Integer, Float, Boolean, VariableReference, RGBColor, Empty, Event, Vector2d, Vector3d]

all_in_casting_preference_order = [Empty, Boolean, Integer, Float, VariableReference, RGBColor, Vector2d, Vector3d, Event]

all_datatypes_by_id = {}
for t in all_datatypes:
    all_datatypes_by_id.update({t.type_id: t})
# treat the now removed datatypes 'Pyvary' and 'Time' as 'Float's
all_datatypes_by_id[3] = Float
all_datatypes_by_id[10] = Float


for datatype in all_datatypes:
    if datatype is not Empty:
        # It is possible for nodes to produce values of type Empty which
        # are not considered constant, because reading a variable should never give
        # constant outputs, even if the variable is invalid. Casting the Empty
        # is however implemented by returning a constant.

        def empty_type_nsvm_cast(prog, bundle, to_datatype=datatype):
            # It is ok to return a bundle of length 1 even if another length is requested
            # because single values are always automatically repeated by nsvm

            wvalues = [
                prog.load_single_constant(dt, default)
                for dt, default
                in zip(to_datatype.nsvm_datatypes, to_datatype.defaults)
            ]
            return to_datatype.wbundle(*wvalues)

        datatype.register_cast_from(Empty, lambda _, new_dt=datatype: new_dt(), empty_type_nsvm_cast)

build_reflexive_casting_closure(all_datatypes)
build_transitive_casting_closure(all_datatypes)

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
    "all_in_casting_preference_order"
]
