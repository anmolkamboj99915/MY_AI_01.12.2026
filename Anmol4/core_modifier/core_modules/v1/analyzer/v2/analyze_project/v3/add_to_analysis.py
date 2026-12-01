def add_to_analysis(analysis, module, result):
    # =========================
    # VALIDATE INPUT
    # =========================
    if not isinstance(analysis, dict):
        return

    if not isinstance(module, str) or not module:
        return

    if not isinstance(result, dict):
        return

    # =========================
    # OPTIONAL: ENSURE RESULT SHAPE (SAFE GUARD)
    # =========================
    file_path = result.get("file_path")
    if not isinstance(file_path, str):
        return

    # =========================
    # STORE RESULT (LATEST WINS)
    # =========================
    analysis[module] = result