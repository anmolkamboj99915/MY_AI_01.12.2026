from ...memory import update_memory


def resolve_injected(module, injector, all_modules, memory):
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

    if injector is not None and not hasattr(injector, "inject"):
        raise TypeError("injector must have an 'inject' method")

    try:
        injected = injector.inject(module) if injector is not None else None
    except Exception:
        return None

    if not isinstance(injected, str):
        return None

    injected = injected.strip().lower()

    if not injected:
        return None

    if injected in normalized_modules:
        if memory is None:
            memory = {}

        if not isinstance(memory, dict):
            raise TypeError("memory must be a dict or None")

        # ✅ FIX: safe update to avoid breaking resolution pipeline
        try:
            update_memory(memory, injected)
        except Exception:
            pass

        return injected

    return None