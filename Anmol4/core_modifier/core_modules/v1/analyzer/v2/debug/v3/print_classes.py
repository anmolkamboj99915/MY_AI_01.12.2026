def print_classes(data):
    # =========================
    # SAFE ACCESS
    # =========================
    if not isinstance(data, dict):
        print("  Classes: []")
        return

    classes = data.get("classes")

    if not isinstance(classes, (list, tuple)):
        print("  Classes: []")
        return

    safe_names = sorted(
        {
            c.get("name")
            for c in classes
            if isinstance(c, dict) and isinstance(c.get("name"), str) and c.get("name")
        }
    )

    print(f"  Classes: {safe_names}")