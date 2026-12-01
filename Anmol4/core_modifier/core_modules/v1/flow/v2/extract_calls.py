import ast


def _get_call_name(node):
    """
    Extract function name from call node.
    Examples:
        foo()            -> foo
        obj.method()     -> obj.method
        a.b.c()          -> a.b.c
    """
    parts = []

    while isinstance(node, ast.Attribute):
        attr = getattr(node, "attr", None)
        if isinstance(attr, str) and attr:
            parts.append(attr)
        node = node.value

    if isinstance(node, ast.Name):
        name = getattr(node, "id", None)
        if isinstance(name, str) and name:
            parts.append(name)

    if parts:
        return ".".join(reversed(parts))

    return None


def extract_calls(tree, module):
    # =========================
    # VALIDATE INPUT
    # =========================
    if not isinstance(tree, ast.AST):
        raise TypeError("tree must be an AST")

    if not isinstance(module, str):
        raise TypeError("module must be a string")

    module = module.strip()
    if not module:
        raise ValueError("module cannot be empty")

    calls = {}

    # =========================
    # MAIN WALK
    # =========================
    for node in ast.walk(tree):

        if isinstance(node, ast.Call):
            func_node = getattr(node, "func", None)
            name = _get_call_name(func_node)

            if not isinstance(name, str) or not name:
                continue

            key = f"{module}.{name}"

            entry = calls.get(key)
            if entry is None:
                entry = {
                    "name": name,
                    "module": module,
                    "count": 0,
                    "lines": []
                }
                calls[key] = entry

            entry["count"] += 1

            lineno = getattr(node, "lineno", 0)
            if isinstance(lineno, int) and lineno > 0:
                entry["lines"].append(lineno)

    # =========================
    # NORMALIZE LINES (DEDUP + SORT)
    # =========================
    for entry in calls.values():
        lines = entry.get("lines")
        if isinstance(lines, list):
            entry["lines"] = sorted({l for l in lines if isinstance(l, int) and l > 0})
        else:
            entry["lines"] = []

    return calls