# (kept for future extensions)

def sanitize_text(text):
    if not isinstance(text, str):
        return str(text or "")
    return text.strip()


def safe_list(value):
    return value if isinstance(value, list) else []