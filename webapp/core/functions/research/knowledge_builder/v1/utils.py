def safe_str(value, default=""):
    try:
        return str(value) if value is not None else default
    except Exception:
        return default


def safe_list(value):
    if isinstance(value, (list, tuple, set)):
        return list(value)
    if value is None:
        return []
    return [value]


def truncate_text(text, limit=10000):
    text = safe_str(text)
    return text[:limit]