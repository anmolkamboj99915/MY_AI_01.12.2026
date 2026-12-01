def resolve_identity(definitions):
    # =========================
    # VALIDATE INPUT
    # =========================
    if not isinstance(definitions, dict):
        raise TypeError("definitions must be a dict")

    identity_map = {}

    # =========================
    # BUILD IDENTITY MAP
    # =========================
    for full_path, data in definitions.items():

        if not isinstance(full_path, str) or not full_path:
            continue

        if not isinstance(data, dict):
            continue

        name = data.get("name")
        module = data.get("module")

        if not isinstance(name, str) or not name:
            continue

        if not isinstance(module, str) or not module:
            continue

        lineno = data.get("lineno", 0)
        if not isinstance(lineno, int):
            lineno = 0

        canonical_key = full_path  # identity = full path (stable)

        if canonical_key not in identity_map:
            identity_map[canonical_key] = {
                "name": name,
                "locations": []
            }

        identity_map[canonical_key]["locations"].append({
            "module": module,
            "full_path": full_path,
            "lineno": lineno
        })

    # =========================
    # DEDUP + SORT + CANONICAL
    # =========================
    for key, val in identity_map.items():

        if not isinstance(val, dict):
            continue

        locations = val.get("locations")

        if not isinstance(locations, list):
            val["locations"] = []
            val["canonical"] = None
            continue

        # --- deduplicate ---
        seen = set()
        unique = []

        for loc in locations:
            if not isinstance(loc, dict):
                continue

            tup = (
                loc.get("module"),
                loc.get("full_path"),
                loc.get("lineno"),
            )

            if tup in seen:
                continue

            seen.add(tup)
            unique.append(loc)

        # --- sort (deepest module first, then earliest line) ---
        unique.sort(
            key=lambda x: (
                -(x.get("module", "").count(".")),  # deeper = higher priority
                x.get("lineno", 0)
            )
        )

        val["locations"] = unique

        # --- canonical selection ---
        val["canonical"] = unique[0] if unique else None

        # =========================
        # OPTIONAL INDEXES (ARCH ALIGNMENT)
        # =========================
        # fast lookup helpers without changing existing structure
        val["by_module"] = {
            loc["module"]: loc for loc in unique if isinstance(loc.get("module"), str)
        }

    return identity_map