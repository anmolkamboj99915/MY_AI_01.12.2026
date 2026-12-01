from ...memory import update_memory


def resolve_sibling(module, current_module, candidates, index_data, memory):
    if not isinstance(index_data, dict):
        raise TypeError("index_data must be a dict")

    if not isinstance(candidates, (list, set, tuple)):
        raise TypeError("candidates must be a list, set, or tuple")

    module = module.strip().lower() if isinstance(module, str) else ""
    current_module = current_module.strip().lower() if isinstance(current_module, str) else ""

    sibling_map = index_data.get("sibling_map", {})
    if not isinstance(sibling_map, dict):
        return None

    siblings = sibling_map.get(current_module, [])
    if not isinstance(siblings, (list, set, tuple)):
        return None

    sibling_set = {
        s.strip().lower()
        for s in siblings
        if isinstance(s, str) and s.strip()
    }

    normalized_candidates = {
        mod.strip().lower()
        for mod in candidates
        if isinstance(mod, str) and mod.strip()
    }

    matches = [
        mod for mod in normalized_candidates
        if mod in sibling_set
    ]

    if len(matches) == 1:
        match = matches[0]

        if memory is None:
            memory = {}

        if not isinstance(memory, dict):
            raise TypeError("memory must be a dict or None")

        # ✅ FIX: safe update to avoid breaking resolver flow
        try:
            update_memory(memory, match)
        except Exception:
            pass

        return match

    return None