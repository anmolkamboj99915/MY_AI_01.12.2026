_IMPORT_MAP = {
    "CodeGenerator": ".code_generator",
}

__all__ = list(_IMPORT_MAP.keys())


def __getattr__(name):
    if name not in _IMPORT_MAP:
        raise AttributeError(f"module {__name__} has no attribute {name}")

    try:
        module_path = _IMPORT_MAP[name]

        from importlib import import_module

        module = import_module(module_path, package=__name__)

        if not hasattr(module, name):
            raise AttributeError(f"{module_path} does not define {name}")

        obj = getattr(module, name)

        # cache
        globals()[name] = obj

        return obj

    except Exception as e:
        raise AttributeError(f"Failed to import {name} → {e}")