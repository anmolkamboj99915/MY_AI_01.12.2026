def debug_index(index_data, limit=5):
    print("\n📦 INDEX SUMMARY")

    if not isinstance(index_data, dict):
        print("Invalid index_data")
        return

    if not isinstance(limit, int):
        limit = 5
    if limit <= 0:
        limit = 0

    all_modules = index_data.get("all_modules")
    file_map = index_data.get("file_map")
    module_to_path = index_data.get("module_to_path")
    collision_map = index_data.get("collision_map")

    if not isinstance(all_modules, (list, set, tuple)):
        all_modules = []
    if not isinstance(file_map, dict):
        file_map = {}
    if not isinstance(module_to_path, dict):
        module_to_path = {}
    if not isinstance(collision_map, dict):
        collision_map = {}

    valid_modules_count = sum(
        1 for m in all_modules
        if isinstance(m, str) and m
    )

    valid_paths_count = sum(
        1 for k, v in module_to_path.items()
        if isinstance(k, str) and k and isinstance(v, str) and v
    )

    print(f"Total modules: {valid_modules_count}")
    print(f"Unique file names: {len(file_map)}")
    print(f"Resolved module paths: {valid_paths_count}")

    collision_count = sum(
        1 for v in collision_map.values()
        if isinstance(v, dict) and isinstance(v.get("count"), int) and v.get("count") > 1
    )
    print(f"Collisions detected: {collision_count}")

    try:
        sample = list(file_map.items())[:limit] if limit > 0 else []
    except Exception:
        sample = []

    print("\nSample mappings:")
    for name, paths in sample:
        if not isinstance(name, str):
            name = str(name) if name is not None else ""
        if not isinstance(paths, (list, set, tuple)):
            paths = []
        safe_paths = sorted(
            p for p in paths
            if isinstance(p, str) and p
        )
        print(f"{name} → {safe_paths}")

    if collision_count > 0 and limit > 0:
        print("\nSample collisions:")
        shown = 0
        for name, data in collision_map.items():
            if shown >= limit:
                break
            if not isinstance(data, dict):
                continue
            count = data.get("count")
            if not isinstance(count, int) or count <= 1:
                continue
            modules = data.get("modules")
            if not isinstance(modules, (list, set, tuple)):
                continue
            safe_modules = sorted(
                m for m in modules
                if isinstance(m, str) and m
            )
            print(f"{name} → {safe_modules}")
            shown += 1