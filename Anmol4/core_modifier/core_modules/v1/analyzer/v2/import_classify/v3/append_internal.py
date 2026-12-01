def append_internal(internal, module):
    if not isinstance(internal, list):
        return

    if not isinstance(module, str) or not module:
        return

    internal.append(module)