from ...memory import update_memory


def should_skip_module(module, current_module, memory):
    if not isinstance(module, str) or not isinstance(current_module, str):
        raise TypeError("module and current_module must be strings")

    module = module.strip().lower()
    current_module = current_module.strip().lower()

    if not module:
        raise ValueError("module cannot be empty or whitespace")

    if module == current_module:
        return True

    if all(c == "." for c in module):
        return True

    root = module.split(".")[0]

    if memory is None:
        memory = {}

    if not isinstance(memory, dict):
        raise TypeError("memory must be a dict or None")

    stdlib = memory.get("stdlib", [])
    if not isinstance(stdlib, (list, set, tuple)):
        stdlib = []

    external = memory.get("external", [])
    if not isinstance(external, (list, set, tuple)):
        external = []

    stdlib = {
        m.strip().lower()
        for m in stdlib
        if isinstance(m, str) and m.strip()
    }

    external = {
        m.strip().lower()
        for m in external
        if isinstance(m, str) and m.strip()
    }

    # ✅ FIX: safe guard update_memory to avoid breaking pipeline
    def _safe_update(mem, mod):
        try:
            update_memory(mem, mod)
        except Exception:
            pass

    # STDLIB check
    if any(module == m or module.startswith(m + ".") for m in stdlib):
        _safe_update(memory, module)
        return True

    # EXTERNAL check
    if any(module == m or module.startswith(m + ".") for m in external):
        _safe_update(memory, module)
        return True

    internal = memory.get("internal", {})
    if not isinstance(internal, dict):
        internal = {}

    internal_keys = {
        k.strip().lower()
        for k in internal.keys()
        if isinstance(k, str) and k.strip()
    }

    if any(
        module == k
        or module.startswith(k + ".")
        or k.startswith(module + ".")
        for k in internal_keys
    ):
        _safe_update(memory, module)
        return False

    return False