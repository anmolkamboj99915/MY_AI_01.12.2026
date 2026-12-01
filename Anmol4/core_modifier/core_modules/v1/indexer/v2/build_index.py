import os


def build_index(project_root, path_file):
    if not isinstance(project_root, str) or not project_root.strip():
        raise TypeError("project_root must be a non-empty string")
    if not isinstance(path_file, str) or not path_file.strip():
        raise TypeError("path_file must be a non-empty string")

    file_map = {}
    all_modules = set()
    module_to_path = {}

    module_to_feature = {}
    module_to_directory = {}
    module_depth = {}
    parent_map = {}
    sibling_map = {}
    collision_map = {}

    project_root = os.path.abspath(os.path.normcase(os.path.normpath(project_root)))

    if not os.path.exists(path_file):
        raise FileNotFoundError(f"path file not found at: {path_file}")

    normalized_lines = []
    seen_paths = set()

    with open(path_file, "r", encoding="utf-8") as f:
        for line in f:
            raw = line.strip()
            if not raw:
                continue

            norm = os.path.abspath(os.path.normcase(os.path.normpath(raw)))

            if norm in seen_paths:
                continue
            seen_paths.add(norm)

            if os.path.isfile(norm):
                normalized_lines.append(norm)

    lines = sorted(normalized_lines)

    root_name = os.path.basename(project_root).lower()

    for full_path in lines:
        if not isinstance(full_path, str) or not full_path.endswith(".py"):
            continue

        try:
            if os.path.normcase(os.path.commonpath([full_path, project_root])) != project_root:
                continue
        except (ValueError, OSError):
            continue

        try:
            rel_path = os.path.relpath(full_path, project_root)
        except ValueError:
            continue

        if not isinstance(rel_path, str) or not rel_path:
            continue

        rel_path = rel_path[:-3] if rel_path.endswith(".py") else rel_path

        parts = [
            p.strip().lower()
            for p in rel_path.replace("\\", ".").replace("/", ".").split(".")
            if isinstance(p, str) and p.strip()
        ]

        if not parts:
            continue

        module_path = ".".join(parts)

        # ✅ FIX: always anchor module to project root
        if module_path == "__init__":
            module_path = root_name
        elif module_path.endswith(".__init__"):
            module_path = module_path[:-9]

        if not module_path.startswith(root_name):
            module_path = f"{root_name}.{module_path}"

        if not module_path:
            continue

        file_name = os.path.basename(full_path)
        if not isinstance(file_name, str) or not file_name.endswith(".py"):
            continue

        file_name = file_name[:-3].lower()

        if file_name == "__init__":
            file_name = module_path.replace(".", "_")

        file_map.setdefault(file_name, []).append(module_path)

        all_modules.add(module_path)
        module_to_path[module_path] = full_path

        parts = module_path.split(".")
        if not parts:
            continue

        feature = parts[1] if len(parts) > 1 and parts[1] else None
        module_to_feature[module_path] = feature

        directory = ".".join(parts[:-1]) if len(parts) > 1 else parts[0]
        module_to_directory[module_path] = directory

        module_depth[module_path] = len(parts)

        parent_map[module_path] = ".".join(parts[:-1]) if len(parts) > 1 else None

        entry = collision_map.setdefault(file_name, {"count": 0, "modules": []})
        entry["modules"].append(module_path)
        entry["count"] += 1

    file_map = {k: sorted(set(v)) for k, v in sorted(file_map.items())}
    module_to_path = dict(sorted(module_to_path.items()))
    all_modules = set(sorted(all_modules))

    temp_dir_map = {}

    for mod, parent in parent_map.items():
        if not isinstance(parent, str) or not parent:
            continue
        temp_dir_map.setdefault(parent, []).append(mod)

    for parent, mods in temp_dir_map.items():
        if not isinstance(mods, list):
            continue
        safe_mods = [m for m in mods if isinstance(m, str) and m]
        for mod in safe_mods:
            sibling_map[mod] = sorted([m for m in safe_mods if m != mod])

    return {
        "file_map": file_map,
        "all_modules": all_modules,
        "module_to_path": module_to_path,
        "module_to_feature": dict(sorted(module_to_feature.items())),
        "module_to_directory": dict(sorted(module_to_directory.items())),
        "module_depth": dict(sorted(module_depth.items())),
        "parent_map": dict(sorted(parent_map.items())),
        "sibling_map": dict(sorted(sibling_map.items())),
        "collision_map": {
            k: {
                "count": v["count"],
                "modules": sorted(set(v["modules"]))
            }
            for k, v in sorted(collision_map.items())
        }
    }