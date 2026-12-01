def append_module(modules, module):
    if not isinstance(modules, list):
        return

    if not isinstance(module, str) or not module:
        return

    modules.append(module)