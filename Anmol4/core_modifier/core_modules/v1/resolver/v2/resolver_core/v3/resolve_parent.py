from ...memory import update_memory


def resolve_parent(module, current_module, index_data, all_modules, memory):
    if not isinstance(module, str) or not isinstance(current_module, str):
        raise TypeError("module and current_module must be strings")

    module = module.strip().lower()
    current_module = current_module.strip().lower()

    if not module:
        raise ValueError("module cannot be empty or whitespace")

    if not isinstance(index_data, dict):
        raise TypeError("index_data must be a dict")

    if not isinstance(all_modules, (list, set, tuple)):
        raise TypeError("all_modules must be a list, set, or tuple")

    normalized_modules = {
        m.strip().lower()
        for m in all_modules
        if isinstance(m, str) and m.strip()
    }

    parent_map = index_data.get("parent_map", {})
    if not isinstance(parent_map, dict):
        return None

    parts = [p for p in module.split(".") if p]
    if not parts:
        return None

    base = parts[-1]

    parent = parent_map.get(current_module, "")
    if not isinstance(parent, str):
        return None

    parent = parent.strip().lower()

    candidate = f"{parent}.{base}" if parent else None

    if (
        candidate
        and candidate in normalized_modules
        and candidate.startswith(parent)
    ):
        if memory is None:
            memory = {}

        if not isinstance(memory, dict):
            raise TypeError("memory must be a dict or None")

        # ✅ FIX: safe update to avoid breaking resolver flow
        try:
            update_memory(memory, candidate)
        except Exception:
            pass

        return candidate

    return None