import json
import os

from core.functions.logging.logger import log_info, log_error

# ✅ storage path
BASE_DIR = os.path.dirname(__file__)
TREND_PATH = os.path.join(BASE_DIR, "trending_features.json")


# ✅ default fallback (safe baseline)
DEFAULT_TRENDS = {
    "fastapi": ["jwt", "rate limiting", "async db"],
    "react": ["zustand", "server components", "hooks"],
    "django": ["orm", "admin panel", "auth"],
    "ai_system": ["agents", "memory", "llm"]
}

# ---------------------------
# INTERNAL HELPERS
# ---------------------------

def _deduplicate_preserve_order(items):
    seen = set()
    result = []

    for item in items:
        if item not in seen:
            seen.add(item)
            result.append(item)

    return result


def _normalize(data):
    if not isinstance(data, dict):
        return {}

    normalized = {}

    for key, values in data.items():
        if not isinstance(key, str) or not isinstance(values, list):
            continue

        clean_values = []

        for v in values:
            if isinstance(v, str) and v.strip():
                clean_values.append(v.lower().strip())

        normalized[key.lower()] = _deduplicate_preserve_order(clean_values)

    return normalized


def _safe_write(data):
    temp_path = TREND_PATH + ".tmp"

    try:
        with open(temp_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

        os.replace(temp_path, TREND_PATH)

    except Exception as e:
        log_error(f"[TREND_STORAGE] Safe write failed → {e}")

        try:
            with open(TREND_PATH, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except Exception as e2:
            log_error(f"[TREND_STORAGE] Fallback write failed → {e2}")


def _ensure_file():
    if not os.path.exists(TREND_PATH):
        log_info("[TREND_STORAGE] Creating default trends file")
        _safe_write(_normalize(DEFAULT_TRENDS))
        return

    # validate existing file
    try:
        with open(TREND_PATH, "r", encoding="utf-8") as f:
            json.load(f)
    except Exception:
        log_error("[TREND_STORAGE] Corrupted file detected, resetting")
        _safe_write(_normalize(DEFAULT_TRENDS))


# ---------------------------
# PUBLIC API
# ---------------------------

def get_trending_features():
    _ensure_file()

    try:
        with open(TREND_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)

        normalized = _normalize(data)

        if not normalized:
            log_error("[TREND_STORAGE] Empty or corrupted data, resetting file")
            fixed = _normalize(DEFAULT_TRENDS)
            _safe_write(fixed)
            return fixed

        return normalized

    except Exception as e:
        log_error(f"[TREND_STORAGE] Read failed → {e}")
        return _normalize(DEFAULT_TRENDS)


def update_trends(new_data):
    """
    Merge new trends into existing storage
    """

    if not isinstance(new_data, dict):
        log_error("[TREND_STORAGE] Invalid update data")
        return

    current = get_trending_features()

    for tech, features in new_data.items():

        if not isinstance(features, list):
            continue

        tech = str(tech).lower().strip()

        if tech not in current:
            current[tech] = []

        for f in features:
            if isinstance(f, str) and f.strip():
                current[tech].append(f.lower().strip())

        current[tech] = _deduplicate_preserve_order(current[tech])

    _safe_write(_normalize(current))

    log_info("[TREND_STORAGE] Trends updated")


def get_repo_patterns():
    return {
        "fastapi": ["routers", "schemas", "services"],
        "django": ["apps", "models", "views"],
        "react": ["components", "hooks", "pages"]
    }