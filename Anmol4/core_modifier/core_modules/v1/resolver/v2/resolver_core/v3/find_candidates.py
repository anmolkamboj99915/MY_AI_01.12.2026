def find_candidates(module, all_modules):
    if not isinstance(module, str):
        raise TypeError("module must be a string")

    module = module.strip().lower()

    if not module:
        raise ValueError("module cannot be empty or whitespace")

    if not isinstance(all_modules, (list, set, tuple)):
        raise TypeError("all_modules must be a list, set, or tuple of strings")

    parts = [p for p in module.split(".") if p]
    if not parts:
        return []

    base = parts[-1]

    # ✅ FIX: sanitize once (avoid repeated normalization + ensure consistency)
    safe_modules = {
        m.strip().lower()
        for m in all_modules
        if isinstance(m, str) and m.strip()
    }

    result = set()

    for mod_norm in safe_modules:
        # exact match (highest priority)
        if mod_norm == module:
            result.add(mod_norm)
            continue

        # strict suffix match
        if mod_norm.endswith(f".{base}"):
            result.add(mod_norm)

    return sorted(result)