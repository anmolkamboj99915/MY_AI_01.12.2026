def append_external(external, module):
    if not isinstance(external, list):
        return

    if not isinstance(module, str) or not module:
        return

    external.append(module)