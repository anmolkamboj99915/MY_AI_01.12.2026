import os


def is_valid_path(path):
    return isinstance(path, str) and os.path.exists(path)


def normalize_path(path):
    try:
        return os.path.abspath(path).replace("\\", "/")
    except Exception:
        return ""


def safe_list(value):
    if isinstance(value, (list, tuple, set)):
        return list(value)
    if value is None:
        return []
    return [value]


def safe_dict(value):
    return value if isinstance(value, dict) else {}