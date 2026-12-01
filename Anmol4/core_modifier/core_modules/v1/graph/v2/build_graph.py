from collections import defaultdict


def build_graph(analysis):
    graph = defaultdict(set)
    reverse_graph = defaultdict(set)
    weighted_graph = defaultdict(dict)

    if not isinstance(analysis, dict):
        raise TypeError("analysis must be a dict")

    for module, data in analysis.items():
        if not isinstance(module, str):
            raise TypeError(f"Invalid module key: {module}")

        if not isinstance(data, dict):
            raise TypeError(f"Invalid data for module: {module}")

        imports = data.get("imports", [])
        import_usage = data.get("import_usage", {})

        if not isinstance(imports, list):
            raise TypeError(f"imports must be a list in module: {module}")
        if not isinstance(import_usage, dict):
            raise TypeError(f"import_usage must be a dict in module: {module}")

        # =========================
        # SANITIZE USAGE
        # =========================
        safe_import_usage = {}
        for k, v in import_usage.items():
            if isinstance(k, str):
                safe_import_usage[k] = bool(v)

        # =========================
        # PRECOMPUTE USED KEYS + PREFIX INDEX
        # =========================
        used_keys = {k for k, v in safe_import_usage.items() if v}

        # optimization: group by root prefix
        prefix_map = defaultdict(set)
        for k in used_keys:
            root = k.split(".", 1)[0]
            prefix_map[root].add(k)

        for imp in imports:
            if not isinstance(imp, dict):
                continue

            target = imp.get("module")

            if not isinstance(target, str) or not target:
                continue

            graph[module].add(target)
            reverse_graph[target].add(module)

            # =========================
            # USAGE CHECK (OPTIMIZED)
            # =========================
            used = target in used_keys

            if not used:
                prefix = target + "."
                root = target.split(".", 1)[0]

                for k in prefix_map.get(root, ()):
                    if k.startswith(prefix):
                        used = True
                        break

            # =========================
            # WEIGHT CALCULATION
            # =========================
            weight = 2 if used else 1

            current_weight = weighted_graph[module].get(target, 0)
            if not isinstance(current_weight, int):
                current_weight = 0

            weighted_graph[module][target] = current_weight + weight

    # =========================
    # FINAL NORMALIZATION
    # =========================
    return {
        "graph": {k: set(v) for k, v in graph.items()},
        "reverse_graph": {k: set(v) for k, v in reverse_graph.items()},

        # backward compatibility
        "reverse": {k: set(v) for k, v in reverse_graph.items()},

        "weighted_graph": {
            k: dict(sorted(v.items()))
            for k, v in sorted(weighted_graph.items())
        }
    }