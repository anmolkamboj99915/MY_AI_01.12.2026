def find_dead_imports(imports, import_usage):
    # =========================
    # NORMALIZE INPUTS
    # =========================
    if not isinstance(import_usage, dict):
        import_usage = {}

    dead_imports = set()

    # precompute used keys for performance
    usage_items = [
        (k, bool(v))
        for k, v in import_usage.items()
        if isinstance(k, str) and k
    ]

    # =========================
    # MAIN LOOP
    # =========================
    for imp in imports or []:
        if not isinstance(imp, dict):
            continue

        module = imp.get("module")
        if not isinstance(module, str) or not module:
            continue

        imp_type = imp.get("type")

        # =========================
        # IMPORT x
        # =========================
        if imp_type == "import":
            alias = imp.get("alias")
            root_name = module.split(".")[0]

            # resolve usable names (alias OR root)
            candidate_names = set()
            if isinstance(alias, str) and alias:
                candidate_names.add(alias)
            candidate_names.add(root_name)
            candidate_names.add(module)

            used = False

            for k, v in usage_items:
                if not v:
                    continue

                # direct match
                if k in candidate_names:
                    used = True
                    break

                # nested access (e.g., os.path)
                if any(k.startswith(name + ".") for name in candidate_names):
                    used = True
                    break

            if not used:
                dead_imports.add(module)

        # =========================
        # FROM x IMPORT y
        # =========================
        elif imp_type == "from":
            names = imp.get("names")
            if not isinstance(names, (list, tuple)):
                continue

            alias_map = imp.get("alias") if isinstance(imp.get("alias"), dict) else {}

            for n in names:
                if not isinstance(n, str) or not n:
                    continue

                alias = alias_map.get(n, n)

                key = f"{module}.{n}"

                # check both alias usage and full import key
                is_used = (
                    import_usage.get(key, False)
                    or any(
                        k == alias or k.startswith(alias + ".")
                        for k, v in usage_items if v
                    )
                )

                if not is_used:
                    dead_imports.add(key)

    # =========================
    # OUTPUT (DETERMINISTIC)
    # =========================
    return sorted(dead_imports)