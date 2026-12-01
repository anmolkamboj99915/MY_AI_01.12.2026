def append_stdlib(stdlib, module):
    if not isinstance(stdlib, list):
        return

    if not isinstance(module, str) or not module:
        return

    stdlib.append(module)