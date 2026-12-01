def build_result(
    file_path,
    imports,
    functions,
    classes,
    used_names,
    import_usage,
    alias_map,
    dead_imports,
    exports
):
    # =========================
    # NORMALIZE FILE PATH
    # =========================
    if not isinstance(file_path, str):
        file_path = str(file_path) if file_path is not None else ""

    # =========================
    # SAFE IMPORTS (STRICT + STABLE)
    # =========================
    safe_imports = []
    for imp in (imports or []):
        if not isinstance(imp, dict):
            continue

        module = imp.get("module")
        if not isinstance(module, str) or not module:
            continue

        lineno = imp.get("lineno")
        lineno = lineno if isinstance(lineno, int) else 0

        safe_imports.append({
            "type": imp.get("type") if isinstance(imp.get("type"), str) else "",
            "module": module,
            "names": imp.get("names") if isinstance(imp.get("names"), (list, tuple)) else [],
            "alias": imp.get("alias") if isinstance(imp.get("alias"), (dict, str)) else None,
            "level": imp.get("level") if isinstance(imp.get("level"), int) else 0,
            "lineno": lineno,
        })

    safe_imports.sort(key=lambda x: x["lineno"])

    # =========================
    # SAFE FUNCTIONS / CLASSES
    # =========================
    def _safe_entities(items):
        result = []
        for item in (items or []):
            if not isinstance(item, dict):
                continue
            name = item.get("name")
            lineno = item.get("lineno")
            if not isinstance(name, str) or not name:
                continue
            result.append({
                "name": name,
                "lineno": lineno if isinstance(lineno, int) else 0
            })
        return result

    safe_functions = _safe_entities(functions)
    safe_classes = _safe_entities(classes)

    # =========================
    # USED NAMES (STRICT STRING SET)
    # =========================
    safe_used_names = sorted({
        n for n in (used_names or [])
        if isinstance(n, str) and n
    })

    # =========================
    # IMPORT USAGE (STRICT MAP)
    # =========================
    safe_import_usage = {}
    if isinstance(import_usage, dict):
        for k, v in import_usage.items():
            if isinstance(k, str) and k:
                safe_import_usage[k] = bool(v)

    # =========================
    # ALIAS MAP (STRICT MAP)
    # =========================
    safe_alias_map = {}
    if isinstance(alias_map, dict):
        for k, v in alias_map.items():
            if isinstance(k, str) and k and isinstance(v, str) and v:
                safe_alias_map[k] = v

    # =========================
    # DEAD IMPORTS (STRICT SET)
    # =========================
    safe_dead_imports = sorted({
        d for d in (dead_imports or [])
        if isinstance(d, str) and d
    })

    # =========================
    # EXPORTS (STRICT IDENTIFIERS)
    # =========================
    safe_exports = sorted({
        e for e in (exports or [])
        if isinstance(e, str) and e
    })

    # =========================
    # FINAL STRUCTURE (CANONICAL OUTPUT CONTRACT)
    # =========================
    return {
        "file_path": file_path,

        # normalized + deterministic
        "imports": safe_imports,

        # validated entities
        "functions": safe_functions,
        "classes": safe_classes,

        # canonical usage signals
        "used_names": safe_used_names,
        "import_usage": safe_import_usage,

        # resolution helpers
        "alias_map": safe_alias_map,

        # cleanup signals
        "dead_imports": safe_dead_imports,

        # identity + export surface
        "exports": safe_exports
    }