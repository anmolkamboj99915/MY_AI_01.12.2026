

# --------------------------------------------------
# BASIC CLEANING
# --------------------------------------------------

def clean_text(text):
    """
    Normalize text:
    - lowercase
    - remove basic punctuation
    - normalize spaces
    """

    if not isinstance(text, str):
        text = str(text or "")

    text = text.lower()

    for ch in [",", "!", "?", ";", "(", ")", "[", "]"]:
        text = text.replace(ch, " ")

    text = " ".join(text.split())

    return text.strip()


# --------------------------------------------------
# TOKENIZATION
# --------------------------------------------------

def tokenize(text):
    """
    Convert text → set of tokens (for matching/scoring)
    """

    cleaned = clean_text(text)

    if not cleaned:
        return []

    return cleaned.split()


# --------------------------------------------------
# SAFE STRING
# --------------------------------------------------

def safe_str(value):
    """
    Convert anything → safe string
    """

    if isinstance(value, str):
        return value

    try:
        return str(value or "")
    except Exception:
        return ""


# --------------------------------------------------
# DEDUPLICATION
# --------------------------------------------------

def deduplicate_texts(items, limit=None):
    """
    Deduplicate list of text items (case-insensitive)
    """

    if not isinstance(items, (list, tuple)):
        return []

    seen = set()
    result = []

    for item in items:
        text = safe_str(item).strip()

        if not text:
            continue

        key = text.lower()

        if key in seen:
            continue

        seen.add(key)
        result.append(text)

        if limit and len(result) >= limit:
            break

    return result


# --------------------------------------------------
# TRUNCATION
# --------------------------------------------------

def safe_truncate(text, max_length):
    """
    Truncate safely without breaking structure
    """

    text = safe_str(text)

    if len(text) <= max_length:
        return text

    trimmed = text[:max_length]

    if "\n" in trimmed:
        parts = trimmed.rsplit("\n", 1)
        if parts and parts[0].strip():
            return parts[0]

    return trimmed