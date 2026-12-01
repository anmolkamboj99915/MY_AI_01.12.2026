from ...memory import update_memory


def resolve_single(module, candidates, memory):
    if not isinstance(candidates, (list, set, tuple)):
        raise TypeError("candidates must be a list, set, or tuple")

    module = module.strip().lower() if isinstance(module, str) else ""

    normalized_candidates = [
        c.strip().lower()
        for c in candidates
        if isinstance(c, str) and c.strip()
    ]

    if not normalized_candidates:
        return None

    if len(normalized_candidates) > 1 and module:
        module_parts = module.split(".")
        if len(module_parts) >= 2:
            feature = module_parts[-2]

            for c in normalized_candidates:
                if f".{feature}." in c:
                    if memory is None:
                        memory = {}

                    if not isinstance(memory, dict):
                        raise TypeError("memory must be a dict or None")

                    # ✅ FIX: safe update (no crash propagation)
                    try:
                        update_memory(memory, c)
                    except Exception:
                        pass

                    return c

    if len(normalized_candidates) > 5:
        return None

    if len(normalized_candidates) == 1:
        candidate = normalized_candidates[0]

        if memory is None:
            memory = {}

        if not isinstance(memory, dict):
            raise TypeError("memory must be a dict or None")

        # ✅ FIX: safe update (no crash propagation)
        try:
            update_memory(memory, candidate)
        except Exception:
            pass

        return candidate

    return None