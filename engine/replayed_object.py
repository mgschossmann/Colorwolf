import inspect


required_value_deserializers = set()
required_reference_deserializers = set()


replayed_object_classes = {}


class ReplayedObject:
    def resolve_tree_path(self, tree_path):
        if len(tree_path) == 0:
            return self
        raise ValueError(f"cannot resolve tree_path '{tree_path}'")

    def resolve_replayed_method(self, name):
        for cls in self.__class__.__mro__:
            if issubclass(cls, ReplayedObject) and cls in replayed_object_classes:
                replayed_methods = replayed_object_classes[cls]
                if name in replayed_methods.keys():
                    method = replayed_methods[name]
                    # lookup (possibly overwritten) method
                    return getattr(self, method.name), method.parameter_types
        raise KeyError(f"cannot resolve method '{name}'")


class _ReplayedMethod:
    def __init__(self, method, reference_parameters=set()):
        self.method = method
        self.reference_parameters = reference_parameters

    def __set_name__(self, owner, name):
        assert issubclass(owner, ReplayedObject)
        self.name = name
        if owner not in replayed_object_classes:
            replayed_object_classes[owner] = {}
        assert name not in replayed_object_classes[owner]
        replayed_object_classes[owner][name] = self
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
                required_reference_deserializers.add(type)
            else:
                required_value_deserializers.add(type)

    def __get__(self, obj, objtype=None):
        return self.method.__get__(obj, objtype)


def replayedmethod(method=None, **kwargs):
    if method is None:
        def decorator(method):
            return _ReplayedMethod(method, **kwargs)
        return decorator
    return _ReplayedMethod(method, **kwargs)

__all__ = ["ReplayedObject", "replayedmethod"]