def print_used_names(data):
    # =========================
    # SAFE DATA ACCESS
    # =========================
    if not isinstance(data, dict):
        print("  Used Names: []")
        return

    used_names = data.get("used_names")

    if not isinstance(used_names, (list, set, tuple)):
        print("  Used Names: []")
        return

    safe_names = sorted(
        n for n in used_names
        if isinstance(n, str) and n
    )

    print(f"  Used Names: {safe_names}")