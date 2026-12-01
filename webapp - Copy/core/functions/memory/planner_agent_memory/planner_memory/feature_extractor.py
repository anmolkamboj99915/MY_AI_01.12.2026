import re


def extract_features(parsed):
    if not isinstance(parsed, dict):
        return []

    features = set()

    files = parsed.get("files", [])
    folders = parsed.get("folders", [])

    if not isinstance(files, list):
        files = []

    if not isinstance(folders, list):
        folders = []

    def safe_path(item):
        if isinstance(item, dict):
            val = item.get("path", "")
        else:
            val = item

        if not isinstance(val, str):
            return ""

        # FIX: normalize properly
        return val.strip().replace("\\", "/").lower()

    # remove duplicates early
    all_paths = list({
        p for p in (
            [safe_path(f) for f in files] +
            [safe_path(f) for f in folders]
        ) if p
    })

    def has_keyword(text, keyword):
        tokens = re.split(r"[\/_\-\.]", text)
        return any(keyword == t for t in tokens)

    rules = {
        "authentication": ["auth", "login", "jwt", "token", "oauth"],
        "api": ["api", "route", "endpoint"],
        "database": ["db", "database", "models", "orm"],
        "testing": ["test", "tests", "pytest"],
        "async": ["async", "await"],
        "ai_ml": ["ai", "ml", "model", "agent"],
        "caching": ["cache", "redis"],
        "config": ["config", "settings", ".env"],
        "docker": ["docker", "dockerfile"],
        "ci_cd": ["ci", "cd", "github/workflows"],
        "logging": ["log", "logger"],
        "frontend": ["react", "frontend", "ui", "templates"],
        "cli": ["cli", "command"],
    }

    for path in all_paths:
        for feature, keywords in rules.items():
            if any(has_keyword(path, k) for k in keywords):
                features.add(feature)

    # ---------------- CONTEXT EXTRACTION ----------------

    metadata = parsed.get("metadata", {})

    goal_text = ""

    if isinstance(metadata, dict):
        goal_text = " ".join([
            str(metadata.get("goal") or ""),
            str(metadata.get("description") or ""),
            " ".join(metadata.get("features", [])) if isinstance(metadata.get("features"), list) else ""
        ])
    
    goal_text = goal_text.lower()

    context_rules = {
        "api": ["api", "endpoint", "route"],
        "backend": ["backend", "server"],
        "database": ["database", "db"],
        "authentication": ["auth", "login", "jwt"],
    }

    for feature, keywords in context_rules.items():
        if any(k in goal_text for k in keywords):
            features.add(feature)

    return sorted(features)