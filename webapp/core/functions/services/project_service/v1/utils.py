def safe_dict(value):
    return value if isinstance(value, dict) else {}


def safe_list(value):
    if isinstance(value, (list, tuple, set)):
        return list(value)
    if value is None:
        return []
    return [value]


def safe_str(value, default=""):
    try:
        return str(value) if value is not None else default
    except Exception:
        return default


def get_or_default(data, key, default=None):
    if isinstance(data, dict):
        return data.get(key, default)
    return default