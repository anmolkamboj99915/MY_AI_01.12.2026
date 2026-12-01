def extract_module(imp):
    if not isinstance(imp, dict):
        return None

    module = imp.get("module")

    if not isinstance(module, str) or not module:
        return None

    return module