import json
import os
import hashlib
import copy

from core.functions.logging.logger import log_info, log_error

BASE_DIR = os.path.dirname(__file__)

PATTERN_PATH = os.path.join(BASE_DIR, "patterns.json")
MISTAKE_PATH = os.path.join(BASE_DIR, "mistakes.json")

MAX_ENTRIES = 300


# ---------------------------
# INTERNAL HELPERS
# ---------------------------

def _safe_write(path, data):
    temp_path = path + ".tmp"
    try:
        with open(temp_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

        os.replace(temp_path, path)

    except Exception as e:
        log_error(f"[MEMORY] Safe write failed → {e}")
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except Exception as e2:
            log_error(f"[MEMORY] Fallback write failed → {e2}")


def _ensure_file(path):
    if not os.path.exists(path):
        log_info(f"[MEMORY] Creating file → {path}")
        _safe_write(path, [])


def _load(path):
    _ensure_file(path)
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        return data if isinstance(data, list) else []

    except Exception as e:
        log_error(f"[MEMORY] Load failed → {e}")
        return []


def _normalize_entry(entry):
    """
    Normalize for stable hashing
    """
    if not isinstance(entry, dict):
        return {}

    normalized = {}

    for k, v in entry.items():
        if k == "count":
            continue

        if isinstance(v, str):
            normalized[k] = v.strip().lower()

        elif isinstance(v, list):
            normalized[k] = sorted(
                [
                    _normalize_entry(i) if isinstance(i, dict)
                    else str(i).strip().lower()
                    for i in v
                    if str(i).strip()
                ],
                key=lambda x: json.dumps(x, sort_keys=True) if isinstance(x, dict) else x
            )

        elif isinstance(v, dict):
            normalized[k] = _normalize_entry(v)
        else:
            normalized[k] = str(v)

    return normalized


def _hash_entry(entry):
    try:
        clean_entry = _normalize_entry(entry)
        raw = json.dumps(clean_entry, sort_keys=True)
        return hashlib.md5(raw.encode()).hexdigest()
    except Exception:
        return None


def _valid_pattern(pattern):
    return isinstance(pattern, dict) and "project_name" in pattern and "features" in pattern


def _valid_mistake(mistake):
    return isinstance(mistake, dict) and "error" in mistake


def _sort_and_trim(data):
    data = [d for d in data if isinstance(d, dict)]
    data.sort(key=lambda x: x.get("count", 1), reverse=True)
    return data[:MAX_ENTRIES]


# ---------------------------
# STORE FUNCTIONS
# ---------------------------

def store_pattern(pattern):
    if not _valid_pattern(pattern):
        log_error("[MEMORY] Invalid pattern input")
        return

    pattern_copy = copy.deepcopy(pattern)

    data = _load(PATTERN_PATH)
    entry_hash = _hash_entry(pattern_copy)

    if not entry_hash:
        log_error("[MEMORY] Pattern hashing failed")
        return

    found = False

    for p in data:
        if not isinstance(p, dict):
            continue

        existing_hash = _hash_entry(p)
        if existing_hash and existing_hash == entry_hash:
            p["count"] = p.get("count", 1) + 1
            found = True
            break

    if not found:
        pattern_copy["count"] = 1
        data.append(pattern_copy)

    data = _sort_and_trim(data)

    _safe_write(PATTERN_PATH, data)
    log_info("[MEMORY] Pattern stored")


def store_mistake(mistake):
    if not _valid_mistake(mistake):
        log_error("[MEMORY] Invalid mistake input")
        return

    mistake_copy = copy.deepcopy(mistake)
    mistake_copy.setdefault("source", "unknown")

    data = _load(MISTAKE_PATH)
    entry_hash = _hash_entry(mistake_copy)

    if not entry_hash:
        log_error("[MEMORY] Mistake hashing failed")
        return

    found = False

    for m in data:
        if not isinstance(m, dict):
            continue

        existing_hash = _hash_entry(m)
        if existing_hash and existing_hash == entry_hash:
            m["count"] = m.get("count", 1) + 1
            found = True
            break

    if not found:
        mistake_copy["count"] = 1
        data.append(mistake_copy)

    data = _sort_and_trim(data)

    _safe_write(MISTAKE_PATH, data)
    log_info("[MEMORY] Mistake stored")


# ---------------------------
# READ FUNCTIONS
# ---------------------------

def get_top_mistakes(limit=5, source=None):
    data = _load(MISTAKE_PATH)

    data = [d for d in data if isinstance(d, dict)]

    if source:
        data = [m for m in data if m.get("source") == source]

    data.sort(key=lambda x: x.get("count", 1), reverse=True)

    return data[:limit]


def get_top_patterns(limit=5):
    data = _load(PATTERN_PATH)

    data = [d for d in data if isinstance(d, dict)]
    data.sort(key=lambda x: x.get("count", 1), reverse=True)

    return data[:limit]