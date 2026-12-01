def debug_graph(graph_data, limit=5):
    # =========================
    # VALIDATE graph_data
    # =========================
    if not isinstance(graph_data, dict):
        print("\n🔗 DEPENDENCY GRAPH")
        print("Invalid graph_data")
        return

    graph = graph_data.get("graph", {})
    weighted = graph_data.get("weighted_graph", {})
    reverse = graph_data.get("reverse_graph") or graph_data.get("reverse", {})

    # =========================
    # VALIDATE STRUCTURES
    # =========================
    if not isinstance(graph, dict):
        graph = {}

    if not isinstance(weighted, dict):
        weighted = {}

    if not isinstance(reverse, dict):
        reverse = {}

    # =========================
    # VALIDATE limit
    # =========================
    if not isinstance(limit, int) or limit < 0:
        limit = 0

    print("\n🔗 DEPENDENCY GRAPH")

    # =========================
    # ITERATION (DETERMINISTIC ORDER)
    # =========================
    for i, module in enumerate(sorted(graph.keys())):
        if i >= limit:
            break

        deps = graph.get(module)

        # =========================
        # SAFE deps handling
        # =========================
        if isinstance(deps, (set, list, tuple)):
            deps_list = sorted(set(deps))
        else:
            deps_list = []

        weights = weighted.get(module, {})
        if not isinstance(weights, dict):
            weights = {}

        # =========================
        # SAFE reverse deps (UPGRADE)
        # =========================
        rev_deps = reverse.get(module, set())
        if isinstance(rev_deps, (set, list, tuple)):
            rev_list = sorted(set(rev_deps))
        else:
            rev_list = []

        # =========================
        # PRINT
        # =========================
        print(f"{module} → {deps_list}")
        print(f"   weights → {dict(sorted(weights.items()))}")
        print(f"   used_by → {rev_list}")