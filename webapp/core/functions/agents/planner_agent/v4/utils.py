import re
import uuid
from typing import List


# ---------------------------
# SAFE STRING NORMALIZATION
# ---------------------------

def normalize_text(value):
    if not isinstance(value, str):
        return ""

    value = value.strip().lower()

    # normalize spaces → underscore
    value = re.sub(r"\s+", "_", value)

    # keep only safe chars
    value = re.sub(r"[^a-z0-9_]", "", value)

    return value


# ---------------------------
# SAFE ID GENERATION
# ---------------------------

def generate_safe_id(prefix="task"):
    try:
        safe_prefix = normalize_text(prefix) or "task"
        return f"{safe_prefix}_{uuid.uuid4().hex[:8]}"
    except Exception:
        return "task_fallback"


# ---------------------------
# CLEAN LIST OF STRINGS
# ---------------------------

def clean_string_list(items: List[str]) -> List[str]:
    if not isinstance(items, list):
        return []

    seen = set()
    result = []

    for item in items:
        if not isinstance(item, str):
            continue

        clean = item.strip()
        if not clean:
            continue

        key = normalize_text(clean)

        if key not in seen:
            seen.add(key)
            result.append(clean)

    return result


# ---------------------------
# SAFE INTEGER
# ---------------------------

def safe_int(value, default=1):
    try:
        return int(value)
    except Exception:
        return default


# ---------------------------
# LIMIT STRING SIZE (SAFE CUT)
# ---------------------------

def safe_truncate(text, max_length=500):
    if not isinstance(text, str):
        return ""

    text = text.strip()

    if len(text) <= max_length:
        return text

    cut = text[:max_length]
    parts = cut.rsplit(" ", 1)

    return parts[0] if len(parts) > 1 else cut


# ---------------------------
# CHECK KEYWORD MATCH
# ---------------------------

def has_keyword(text: str, keyword: str) -> bool:
    if not isinstance(text, str) or not isinstance(keyword, str):
        return False

    text = text.lower()
    keyword = keyword.lower()

    return keyword in text