def find_similar_projects(registry, features):
    if not isinstance(registry, list):
        return []

    if not isinstance(features, list):
        features = []

    # normalize input features
    input_features = set()

    for f in features:
        if isinstance(f, str):
            f = f.strip().lower()
            if f:
                input_features.add(f)

    if not input_features:
        return []

    # ✅ FIX: define once
    def _normalize_feature(f):
        return f.strip().lower().replace("-", "_")

    # ✅ FIX: normalize ONCE (moved outside loop)
    input_features = {
        _normalize_feature(f)
        for f in input_features
    }

    results = []

    for project in registry:
        if not isinstance(project, dict):
            continue

        project_features = project.get("features", [])

        if not isinstance(project_features, list):
            continue

        project_features = set(
            _normalize_feature(f)
            for f in project_features
            if isinstance(f, str) and f.strip()
        )

        if not project_features:
            continue

        overlap = project_features & input_features

        if not overlap:
            continue

        # Jaccard similarity
        union = project_features | input_features
        score = len(overlap) / max(len(union), 1)

        if score < 0.2:
            continue

        name = project.get("project_name")
        if not isinstance(name, str) or not name.strip():
            continue

        results.append({
            "project_name": name.strip(),
            "features": sorted(project_features),
            "score": round(score, 3)
        })

    results.sort(key=lambda x: x["score"], reverse=True)

    return results[:5]