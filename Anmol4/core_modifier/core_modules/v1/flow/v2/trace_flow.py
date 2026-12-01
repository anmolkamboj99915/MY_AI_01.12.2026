def trace_flow(call_graph, identity_map, start_module, max_depth=10):
    # =========================
    # VALIDATE INPUT
    # =========================
    if not isinstance(call_graph, dict):
        raise TypeError("call_graph must be a dict")

    if not isinstance(identity_map, dict):
        raise TypeError("identity_map must be a dict")

    if not isinstance(start_module, str) or not start_module.strip():
        raise ValueError("start_module must be a non-empty string")

    if not isinstance(max_depth, int) or max_depth <= 0:
        raise ValueError("max_depth must be a positive integer")

    start_module = start_module.strip()

    # =========================
    # PRE-BUILD FAST LOOKUP (CRITICAL UPGRADE)
    # avoids repeated identity_map scans
    # =========================
    canonical_lookup = {}
    for key, val in identity_map.items():
        if not isinstance(val, dict):
            continue

        canonical = val.get("canonical")
        if not isinstance(canonical, dict):
            continue

        module = canonical.get("module")
        if not isinstance(module, str) or not module:
            continue

        canonical_lookup[key] = module

    # =========================
    # DFS TRACE
    # =========================
    paths = []

    def dfs(current, path, depth, visited):
        if depth > max_depth:
            return

        if current in visited:
            return

        visited.add(current)
        path.append(current)

        callees = call_graph.get(current, set())

        if not isinstance(callees, (list, set, tuple)) or not callees:
            paths.append(path.copy())
        else:
            for callee in callees:
                if not isinstance(callee, str) or not callee:
                    continue

                # =========================
                # FAST CANONICAL RESOLUTION
                # =========================
                next_node = canonical_lookup.get(callee, callee)

                dfs(next_node, path, depth + 1, visited)

        path.pop()
        visited.remove(current)

    dfs(start_module, [], 0, set())

    return paths