from abc import ABC, abstractmethod
import inspect


required_value_serializers = set()
required_reference_serializers = set()


class RecordedObject(ABC):
    @abstractmethod
    def get_recorder(self):
        pass

    @abstractmethod
    def serialize_tree_position(self):
        pass


class _RecordedBoundMethod:
    def __init__(self, recorded_method, obj, objtype):
        self.recorded_method = recorded_method
        self.obj = obj
        self.objtype = objtype

    def __call__(self, *args, **kwargs):
        recorder = self.obj.get_recorder()
        if recorder is None:
            return self.recorded_method.method.__get__(self.obj, self.objtype)(*args, **kwargs)
        
        recorder.enter_method_call(self.recorded_method, self.obj, args, kwargs)
        try:
            retval = self.recorded_method.method.__get__(self.obj, self.objtype)(*args, **kwargs)
        except Exception:
            recorder.exception_raised()
            raise
        recorder.exit_method_call(self.recorded_method, self.obj, args, kwargs, retval)
        return retval


class _RecordedMethod:
    def __init__(self, method, only_if_true=False, record_after_call=False, reference_parameters=set()):
        self.method = method
        self.only_if_true = only_if_true
        self.record_after_call = only_if_true or record_after_call
        self.reference_parameters = reference_parameters

    def __set_name__(self, owner, name):
        assert issubclass(owner, RecordedObject)
        self.name = name
        self.signature = inspect.signature(self.method)

        for param in list(self.signature.parameters.values()):
            assert param.kind in [inspect.Parameter.POSITIONAL_OR_KEYWORD, inspect.Parameter.POSITIONAL_OR_KEYWORD]
        self.parameter_types = tuple(
            (param.annotation, param.name in self.reference_parameters)
            for param in list(self.signature.parameters.values())[1:]
        )  # tuple of (type, is_reference) tuples
        for (type, is_reference) in self.parameter_types:
            assert type != inspect.Parameter.empty, f"Missing type annotation in {self.name}"
            if is_reference:
                required_reference_serializers.add(type)
            else:
                required_value_serializers.add(type)

    def __get__(self, obj, objtype=None):
        return _RecordedBoundMethod(self, obj, objtype)


def recordedmethod(method=None, **kwargs):
    if method is None:
        def decorator(method):
            return _RecordedMethod(method, **kwargs)
        return decorator
    return _RecordedMethod(method, **kwargs)

__all__ = ["RecordedObject", "recordedmethod"]