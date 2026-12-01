from ...memory import update_memory


def resolve_feature(module, current_module, candidates, index_data, memory):
    if not isinstance(index_data, dict):
        raise TypeError("index_data must be a dict")

    if not isinstance(module, str) or not isinstance(current_module, str):
        raise TypeError("module and current_module must be strings")

    module = module.strip().lower()
    current_module = current_module.strip().lower()

    if not module:
        raise ValueError("module cannot be empty or whitespace")

    if not isinstance(candidates, (list, set, tuple)):
        raise TypeError("candidates must be a list, set, or tuple")

    normalized_candidates = [
        mod.strip().lower()
        for mod in candidates
        if isinstance(mod, str) and mod.strip()
    ]

    if not normalized_candidates:
        return None

    module_to_feature = index_data.get("module_to_feature", {})
    if not isinstance(module_to_feature, dict):
        return None

    current_feature = module_to_feature.get(current_module)

    matches = [
        mod for mod in normalized_candidates
        if current_feature is not None and module_to_feature.get(mod) == current_feature
    ]

    if len(matches) == 1:
        if memory is None:
            memory = {}

        if not isinstance(memory, dict):
            raise TypeError("memory must be a dict or None")

        # ✅ FIX: safe update (no crash propagation)
        try:
            update_memory(memory, matches[0])
        except Exception:
            pass

        return matches[0]

    return None