from ...memory import update_memory


def resolve_direct(module, all_modules, memory):
    if not isinstance(module, str):
        raise TypeError("module must be a string")

    module = module.strip().lower()

    if not module:
        raise ValueError("module cannot be empty or whitespace")

    if not isinstance(all_modules, (list, set, tuple)):
        raise TypeError("all_modules must be a list, set, or tuple")

    normalized_modules = {
        m.strip().lower()
        for m in all_modules
        if isinstance(m, str) and m.strip()
    }

    if module in normalized_modules:
        if memory is None:
            memory = {}

        if not isinstance(memory, dict):
            raise TypeError("memory must be a dict or None")

        # ✅ FIX: safe update to prevent breaking resolver chain
        try:
            update_memory(memory, module)
        except Exception:
            pass

        return module

    return None