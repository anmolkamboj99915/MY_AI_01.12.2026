def summarize_code(file_path, code):
    """
    Generate a lightweight summary of code for memory storage.
    This must be fast, deterministic, and safe.
    """

    try:
        file_path = str(file_path or "unknown_file")

        if not code or not isinstance(code, str):
            return f"{file_path} contains empty or invalid code"

        lines = code.strip().split("\n")[:50]

        # Take first meaningful lines only
        preview_lines = [line.strip() for line in lines if line.strip()][:10]

        if not preview_lines:
            return f"{file_path} contains no meaningful content"

        preview = " ".join(preview_lines)[:200]

        return f"{file_path} contains: {preview}"

    except Exception:
        return f"{file_path} summary unavailable"