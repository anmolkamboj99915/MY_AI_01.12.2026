def build_import_usage(imports, used_names):
    # =========================
    # NORMALIZE INPUTS
    # =========================
    if not isinstance(used_names, (set, list, tuple)):
        used_names = set()
    else:
        used_names = {
            n for n in used_names
            if isinstance(n, str) and n
        }

    import_usage = {}

    # =========================
    # PRECOMPUTE FOR PERFORMANCE
    # =========================
    used_names_list = list(used_names)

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
        # IMPORT x.y.z
        # =========================
        if imp_type == "import":
            alias = imp.get("alias")
            root_name = module.split(".")[0]

            candidate_names = set()

            if isinstance(alias, str) and alias:
                candidate_names.add(alias)

            candidate_names.add(root_name)
            candidate_names.add(module)

            used = False

            for name in candidate_names:
                if name in used_names:
                    used = True
                    break

                # nested usage (e.g., os.path)
                if any(k.startswith(name + ".") for k in used_names_list):
                    used = True
                    break

            import_usage[module] = used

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

                used = (
                    alias in used_names
                    or any(k.startswith(alias + ".") for k in used_names_list)
                )

                import_usage[key] = used

    return import_usage