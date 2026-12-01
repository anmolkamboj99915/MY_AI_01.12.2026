def debug_resolutions(resolutions, limit=5):
    print("\n🧠 RESOLUTION PREVIEW\n")

    if not isinstance(resolutions, (list, tuple)):
        print("Invalid resolutions")
        return

    if not isinstance(limit, int):
        limit = 5
    if limit <= 0:
        limit = 0

    valid_resolutions = [
        r for r in resolutions
        if isinstance(r, dict)
    ]

    print(f"Total valid resolutions: {len(valid_resolutions)}")

    if limit == 0:
        return

    count = 0
    for r in valid_resolutions:
        if count >= limit:
            break

        original = r.get("original")
        resolved = r.get("resolved")
        lineno = r.get("lineno")

        if not isinstance(original, str) or not original.strip():
            original = "UNKNOWN"
        else:
            original = original.strip()

        if not isinstance(resolved, str) or not resolved.strip():
            resolved = "UNKNOWN"
        else:
            resolved = resolved.strip()

        if not isinstance(lineno, int):
            lineno = "?"

        print(f"{original} → {resolved} (line {lineno})")
        count += 1