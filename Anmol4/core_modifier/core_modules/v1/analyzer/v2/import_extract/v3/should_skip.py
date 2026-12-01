def should_skip(module):
    if not isinstance(module, str):
        return True

    module = module.strip()

    if not module:
        return True

    # skip invalid dotted-only modules like "." or ".."
    if all(c == "." for c in module):
        return True

    return False