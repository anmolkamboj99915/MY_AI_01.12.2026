def resolve_ambiguous(module, candidates, context=None):
    if not isinstance(module, str):
        raise TypeError("module must be a string")

    module = module.strip().lower()

    if not module:
        raise ValueError("module cannot be empty or whitespace")

    if not isinstance(candidates, list):
        raise TypeError("candidates must be a list")

    clean_candidates = []
    for c in candidates:
        if isinstance(c, str):
            c_norm = c.strip().lower()
            if c_norm:
                clean_candidates.append(c_norm)

    if not clean_candidates:
        return None

    candidates = sorted(set(clean_candidates))

    if len(candidates) == 1:
        return candidates[0]

    if context is None:
        context = {}
    elif not isinstance(context, dict):
        raise TypeError("context must be a dict")

    reverse_graph = context.get("reverse_graph", {})
    if not isinstance(reverse_graph, dict):
        reverse_graph = {}

    module_to_feature = context.get("module_to_feature", {})
    if not isinstance(module_to_feature, dict):
        module_to_feature = {}

    def score(candidate):
        s = 0

        m_feat = module_to_feature.get(module)
        c_feat = module_to_feature.get(candidate)
        if isinstance(m_feat, str) and isinstance(c_feat, str) and m_feat == c_feat:
            s += 5

        neighbors = reverse_graph.get(candidate)
        if isinstance(neighbors, (set, list, tuple)):
            if module in neighbors:
                s += 1

        s -= abs(module.count(".") - candidate.count("."))

        return s

    scored = [(c, score(c)) for c in candidates]

    scored.sort(key=lambda x: (-x[1], x[0]))

    if len(scored) < 2:
        return scored[0][0]

    # ✅ FIX: strict ambiguity check (prevent unstable resolution)
    if scored[0][1] == scored[1][1]:
        return None

    if scored[0][1] - scored[1][1] < 2:
        return None

    return scored[0][0]