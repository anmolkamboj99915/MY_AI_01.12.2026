def extract_error(output, error):
    error = str(error) if error else ""
    output = str(output) if output else ""

    if error.strip():
        return {"type": "stderr", "message": error.strip()[:5000]}

    output_lower = output.lower()

    if output and (
        "traceback (most recent call last)" in output_lower
        or "exception:" in output_lower
        or "error:" in output_lower
    ):
        return {"type": "stdout", "message": output.strip()[:5000]}

    return None