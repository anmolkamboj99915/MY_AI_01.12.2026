def normalize_module(module):
    if not isinstance(module, str):
        raise TypeError("module must be a string")

    module = module.strip().lower()

    if not module:
        raise ValueError("module cannot be empty after normalization")

    parts = [
        p.strip()
        for p in module.replace("\\", ".").replace("/", ".").split(".")
        if isinstance(p, str) and p.strip()
    ]

    if not parts:
        raise ValueError("module cannot be empty after normalization")

    return ".".join(parts)


def get_parent_module(module_path):
    if not isinstance(module_path, str):
        raise TypeError("module_path must be a string")

    module_path = module_path.strip()
    if not module_path:
        return ""

    parts = [
        p.strip()
        for p in module_path.split(".")
        if isinstance(p, str) and p.strip()
    ]

    if len(parts) > 1:
        return ".".join(parts[:-1])

    return parts[0] if parts else ""


def get_file_name(module_path):
    if not isinstance(module_path, str):
        raise TypeError("module_path must be a string")

    module_path = module_path.strip()
    if not module_path:
        return ""

    parts = [
        p.strip()
        for p in module_path.split(".")
        if isinstance(p, str) and p.strip()
    ]

    return parts[-1] if parts else ""


def is_internal_module(module, all_modules):
    if not isinstance(module, str):
        raise TypeError("module must be a string")

    if not isinstance(all_modules, (set, list, tuple)):
        raise TypeError("all_modules must be a set, list, or tuple")

    try:
        module = normalize_module(module)
    except Exception:
        return False

    if not module:
        return False

    # ✅ FIX: avoid repeated conversion and ensure type safety
    if not isinstance(all_modules, set):
        all_modules = {
            m for m in all_modules
            if isinstance(m, str) and m
        }

    return module in all_modules