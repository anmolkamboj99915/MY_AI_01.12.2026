from ...memory import update_memory


def resolve_fallback(module, candidates, index_data, memory):
    if not isinstance(module, str):
        raise TypeError("module must be a string")

    module = module.strip().lower()

    if not module:
        raise ValueError("module cannot be empty or whitespace")

    if "." not in module:
        if not isinstance(index_data, dict):
            raise TypeError("index_data must be a dict")

        file_map = index_data.get("file_map", {})
        if not isinstance(file_map, dict):
            return None

        fallback = file_map.get(module, [])

        if not isinstance(fallback, (list, set, tuple)):
            return None

        clean_fallback = {
            f.strip().lower()
            for f in fallback
            if isinstance(f, str) and f.strip()
        }

        fallback = sorted(clean_fallback)

        if len(fallback) == 1:
            if memory is None:
                memory = {}

            if not isinstance(memory, dict):
                raise TypeError("memory must be a dict or None")

            # ✅ FIX: safe update to avoid breaking resolver flow
            try:
                update_memory(memory, fallback[0])
            except Exception:
                pass

            return fallback[0]

        if len(fallback) > 1:
            return None

    return None