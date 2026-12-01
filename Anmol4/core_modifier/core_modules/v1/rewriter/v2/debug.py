def preview_changes(resolutions, limit=5):
    print("\n✏️ REWRITE PREVIEW\n")

    if not isinstance(resolutions, (list, tuple)):
        resolutions = []

    if not isinstance(limit, int) or limit <= 0:
        limit = 0

    count = 0
    for r in resolutions:
        if count >= limit:
            break

        if not isinstance(r, dict):
            continue

        original = r.get("original")
        resolved = r.get("resolved")
        lineno = r.get("lineno")

        if not isinstance(original, str) or not original.strip():
            continue

        if not isinstance(resolved, str) or not resolved.strip():
            continue

        if original.strip() == resolved.strip():
            continue

        if not isinstance(lineno, int):
            lineno = "?"

        print(f"{original.strip()}  →  {resolved.strip()}  (line {lineno})")
        count += 1