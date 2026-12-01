def generate_strategy(parsed):

    if not isinstance(parsed, dict):
        return {}

    files = parsed.get("files", [])
    folders = parsed.get("folders", [])

    # -------- FALLBACK SOURCE ALIGNMENT (CRITICAL) --------
    if not files and not folders:
        steps = parsed.get("steps", [])

        if isinstance(steps, list):
            files = [
                str(s.get("task") or s.get("description") or "")
                for s in steps
                if isinstance(s, dict)
            ]

    if not isinstance(files, list):
        files = []

    if not isinstance(folders, list):
        folders = []

    def _normalize_text(item):
        if isinstance(item, dict):
            val = item.get("path") or item.get("task") or item.get("description") or ""
        else:
            val = item

        if not isinstance(val, str):
            return ""

        return val.lower()
    
    def _normalize_feature_set(features):
        # -------- FORCE SET (CRITICAL FIX) --------
        if not isinstance(features, set):
            features = set(features) if isinstance(features, (list, tuple)) else set()

        # -------- CLEAN INPUT FEATURES (CRITICAL FIX) --------
        cleaned = set()

        for f in features:
            if not isinstance(f, str):
                continue

            f = f.strip().lower()
            if not f:
                continue

            cleaned.add(f)

        features = cleaned

        normalized = set()

        for f in features:
            if "auth" in f:
                normalized.add("authentication")
            if "api" in f:
                normalized.add("api")
            if "db" in f or "database" in f:
                normalized.add("database")
            if "test" in f:
                normalized.add("testing")
            if "cache" in f:
                normalized.add("caching")
            if "async" in f:
                normalized.add("async")
            if "ai" in f or "ml" in f or "model" in f:
                normalized.add("ai_ml")

        # -------- ADD THIS --------
        if not features and not normalized:
            return set()

        return features.union(normalized)

    paths = []
    for f in files:
        p = _normalize_text(f)
        if p:
            paths.append(p)

    folder_paths = []
    for f in folders:
        p = _normalize_text(f)
        if p:
            folder_paths.append(p)

    all_paths = paths + folder_paths

    # ---------------- TYPE ----------------
    metadata = parsed.get("metadata") or {}
    project_type = str(metadata.get("type", "")).lower()

    # ---------------- FEATURES ----------------
    # ---------------- FEATURES (UNIFIED SOURCE) ----------------
    try:
        from core.functions.memory.planner_agent_memory.planner_memory.feature_extractor import extract_features

        parsed_context = {
            "files": files,
            "folders": folders,
            "metadata": metadata
        }

        extracted = extract_features(parsed_context)

        if not isinstance(extracted, list):
            extracted = []

        features = set(
            f.strip().lower()
            for f in extracted
            if isinstance(f, str) and f.strip()
        )

        # -------- METADATA FEATURES --------
        meta_feats = metadata.get("features", [])
        
        # -------- MERGE METADATA FEATURES FIRST --------
        if isinstance(meta_feats, list):
            for f in meta_feats:
                if isinstance(f, str) and f.strip():
                    features.add(f.strip().lower())

        # -------- FEATURE NORMALIZATION BOOST --------
        features = _normalize_feature_set(features)
                    
        # -------- FALLBACK HEURISTICS (IF EXTRACTION IS WEAK) --------
        core_signals = {"api", "authentication", "database", "ai_ml"}

        if not features or not (features & core_signals):
            for path in all_paths:
                if "api" in path:
                    features.add("api")
                if "auth" in path:
                    features.add("authentication")
                if "db" in path:
                    features.add("database")

            # -------- RE-RUN NORMALIZATION AFTER FALLBACK --------
            features = _normalize_feature_set(features)

    except Exception:
        features = set()

        # -------- INCLUDE METADATA (CONSISTENCY FIX) --------
        meta_feats = metadata.get("features", [])
        if isinstance(meta_feats, list):
            for f in meta_feats:
                if isinstance(f, str) and f.strip():
                    features.add(f.strip().lower())

        # -------- SAFE FALLBACK (CRITICAL) --------
        for path in all_paths:
            if "api" in path:
                features.add("api")
            if "auth" in path:
                features.add("authentication")
            if "db" in path:
                features.add("database")

        # -------- NORMALIZATION --------
        features = _normalize_feature_set(features)
        
    # -------- FINAL FEATURE CLEANUP (CRITICAL) --------
    allowed = {"api", "authentication", "database", "testing", "caching", "async", "ai_ml"}

    core_features = {f for f in features if f in allowed}
    extra_features = {f for f in features if f not in allowed}

    features = core_features.union(extra_features)
        
    # ---------------- PATTERNS ----------------
    try:
        from core.functions.memory.planner_agent_memory.planner_learning.knowledge_store import get_top_patterns
        top_patterns = get_top_patterns(limit=3)
        if not isinstance(top_patterns, list):
            top_patterns = []
    except Exception:
        top_patterns = []

    # ---------------- TRENDS ----------------
    try:
        from core.functions.memory.planner_agent_memory.planner_intelligence.github_intelligence import get_trending_features
        trends = get_trending_features()
        trend_features = trends.get(project_type, []) if isinstance(trends, dict) else []
        if not isinstance(trend_features, list):
            trend_features = []
    except Exception:
        trend_features = []

    # ---------------- PHASES ----------------

    phase_1 = ["project setup", "environment configuration"]
    phase_2 = []
    phase_3 = []
    phase_4 = []
    phase_5 = [
        "analyze system weaknesses",
        "propose architectural improvements",
        "optimize modular structure",
        "identify automation opportunities"
    ]

    # --- core features ---
    if "api" in features:
        phase_2.append("build API endpoints")

    if "authentication" in features:
        phase_2.append("implement authentication system")

    if "database" in features:
        phase_2.append("design database models")

    if "ai_ml" in features:
        phase_2.append("integrate AI/ML components")

    if not phase_2:
        phase_2.append("implement core application logic")

    # --- pattern reinforcement ---
    for p in top_patterns[:3]:
        if not isinstance(p, dict):
            continue

        feats = p.get("features", [])
        if not isinstance(feats, list):
            continue

        for f in feats[:3]:
            if isinstance(f, str) and f.strip():
                phase_2.append(f"apply proven pattern: {f.strip()[:100]}")

    # --- enhancements ---
    if "testing" in features:
        phase_3.append("expand test coverage")
    else:
        phase_3.append("add testing framework")

    if "caching" in features:
        phase_3.append("optimize caching layer")
    else:
        phase_3.append("introduce caching")

    if "async" in features:
        phase_3.append("optimize async workflows")

    # --- trends ---
    for t in trend_features[:5]:
        if isinstance(t, str) and t.strip():
            phase_3.append(f"apply modern practice: {t.strip()[:100]}")

    phase_3.append("improve error handling and logging")

    # --- production ---
    phase_4.extend([
        "add CI/CD pipeline",
        "optimize performance",
        "add monitoring and logging",
        "security hardening"
    ])

    # ---------------- CLEANUP ----------------

    def _clean(items, max_items=10):
        seen = set()
        result = []

        for item in items:
            if not isinstance(item, str):
                continue

            item = item.strip()
            if not item or item in seen:
                continue

            seen.add(item)
            result.append(item)

            if len(result) >= max_items:
                break

        return result

    strategy = {
        "phase_1": _clean(phase_1),
        "phase_2": _clean(phase_2),
        "phase_3": _clean(phase_3),
        "phase_4": _clean(phase_4),
        "phase_5": _clean(phase_5),
    }

    # -------- STRATEGY SIGNAL (CRITICAL FIX) --------
    strategy_signal = "adaptive"

    if "ai_ml" in features:
        strategy_signal = "aggressive"
    elif "authentication" in features or "database" in features:
        strategy_signal = "conservative"

    strategy["strategy_mode"] = strategy_signal

    # -------- ADD THIS (CRITICAL FIX) --------
    strategy["strategy"] = strategy_signal   # ← string version for daemon

    return strategy