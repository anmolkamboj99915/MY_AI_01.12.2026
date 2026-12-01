def get_dependencies(graph_data, module):
    if not isinstance(graph_data, dict):
        raise TypeError("graph_data must be a dict")

    if not isinstance(module, str) or not module:
        raise TypeError("module must be a non-empty string")

    graph = graph_data.get("graph", {})
    if not isinstance(graph, dict):
        return []

    deps = graph.get(module, [])

    if not isinstance(deps, (list, set, tuple)):
        return []

    # deterministic + deduplicated
    return sorted(set(d for d in deps if isinstance(d, str) and d))


def get_dependents(graph_data, module):
    if not isinstance(graph_data, dict):
        raise TypeError("graph_data must be a dict")

    if not isinstance(module, str) or not module:
        raise TypeError("module must be a non-empty string")

    reverse = graph_data.get("reverse_graph") or graph_data.get("reverse", {})
    if not isinstance(reverse, dict):
        return []

    deps = reverse.get(module, [])

    if not isinstance(deps, (list, set, tuple)):
        return []

    return sorted(set(d for d in deps if isinstance(d, str) and d))


def get_weighted_dependencies(graph_data, module):
    if not isinstance(graph_data, dict):
        raise TypeError("graph_data must be a dict")

    if not isinstance(module, str) or not module:
        raise TypeError("module must be a non-empty string")

    weighted = graph_data.get("weighted_graph", {})
    if not isinstance(weighted, dict):
        return {}

    result = weighted.get(module, {})

    if not isinstance(result, dict):
        return {}

    # sanitize + copy
    safe = {}
    for k, v in result.items():
        if isinstance(k, str) and k and isinstance(v, (int, float)):
            safe[k] = v

    return safe


def get_top_dependencies(graph_data, module, k=3):
    if not isinstance(k, int) or k <= 0:
        raise ValueError("k must be a positive integer")

    weighted = get_weighted_dependencies(graph_data, module)

    safe_items = [
        (dep, val)
        for dep, val in weighted.items()
        if isinstance(dep, str) and dep and isinstance(val, (int, float))
    ]

    # deterministic: sort by weight DESC, then name ASC
    sorted_deps = sorted(
        safe_items,
        key=lambda x: (-x[1], x[0])
    )

    return [dep for dep, _ in sorted_deps[:k]]