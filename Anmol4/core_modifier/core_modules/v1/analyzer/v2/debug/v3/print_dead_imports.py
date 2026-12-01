def print_dead_imports(data):
    # =========================
    # SAFE DATA ACCESS
    # =========================
    if not isinstance(data, dict):
        print("  Dead Imports: []")
        return

    dead_imports = data.get("dead_imports")

    if not isinstance(dead_imports, (list, set, tuple)):
        print("  Dead Imports: []")
        return

    safe_dead = sorted(
        d for d in dead_imports
        if isinstance(d, str) and d
    )

    print(f"  Dead Imports: {safe_dead}")