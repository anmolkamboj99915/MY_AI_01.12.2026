def print_functions(data):
    # =========================
    # SAFE ACCESS
    # =========================
    if not isinstance(data, dict):
        print("  Functions: []")
        return

    functions = data.get("functions")

    if not isinstance(functions, (list, tuple)):
        print("  Functions: []")
        return

    safe_names = sorted(
        {
            f.get("name")
            for f in functions
            if isinstance(f, dict) and isinstance(f.get("name"), str) and f.get("name")
        }
    )

    print(f"  Functions: {safe_names}")