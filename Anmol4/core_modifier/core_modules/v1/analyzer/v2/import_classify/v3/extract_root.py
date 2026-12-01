def extract_root(module):
    if not isinstance(module, str) or not module:
        return None

    root = module.split(".", 1)[0]

    return root if root else None