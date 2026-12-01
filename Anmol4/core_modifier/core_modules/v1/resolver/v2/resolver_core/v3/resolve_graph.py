from ...memory import update_memory


def resolve_graph(module, current_module, candidates, graph, memory):
    if not isinstance(graph, dict):
        raise TypeError("graph must be a dict")

    if not isinstance(module, str) or not isinstance(current_module, str):
        raise TypeError("module and current_module must be strings")

    module = module.strip().lower()
    current_module = current_module.strip().lower()

    if not module:
        raise ValueError("module cannot be empty or whitespace")

    if not isinstance(candidates, (list, set, tuple)):
        raise TypeError("candidates must be a list, set, or tuple")

    normalized_candidates = {
        mod.strip().lower()
        for mod in candidates
        if isinstance(mod, str) and mod.strip()
    }

    if not normalized_candidates:
        return None

    dependencies = graph.get(current_module, set())
    if not isinstance(dependencies, (set, list, tuple)):
        dependencies = []

    dependencies = {
        d.strip().lower()
        for d in dependencies
        if isinstance(d, str) and d.strip()
    }

    reverse_matches = []
    for mod in normalized_candidates:
        targets = graph.get(mod, set())

        if not isinstance(targets, (set, list, tuple)):
            continue

        targets = {
            t.strip().lower()
            for t in targets
            if isinstance(t, str) and t.strip()
        }

        if current_module in targets:
            reverse_matches.append(mod)

    direct_matches = dependencies.intersection(normalized_candidates)

    graph_matches = set(direct_matches).union(reverse_matches)

    if len(graph_matches) == 1:
        match = next(iter(graph_matches))

        if memory is None:
            memory = {}

        if not isinstance(memory, dict):
            raise TypeError("memory must be a dict or None")

        # ✅ FIX: safe update (no crash propagation)
        try:
            update_memory(memory, match)
        except Exception:
            pass

        return match

    return None