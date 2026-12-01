from collections import defaultdict


def build_reverse_graph(graph):
    reverse = defaultdict(set)

    if not isinstance(graph, dict):
        raise TypeError("graph must be a dict")

    for src, targets in graph.items():
        if not isinstance(src, str) or not src.strip():
            continue  # safer than raising → keeps pipeline stable

        if not isinstance(targets, (set, list, tuple)):
            continue

        for tgt in targets:
            if not isinstance(tgt, str) or not tgt.strip():
                continue

            reverse[tgt].add(src)

    # =========================
    # NORMALIZATION (DETERMINISTIC OUTPUT)
    # =========================
    return {
        k: set(sorted(v))
        for k, v in reverse.items()
    }