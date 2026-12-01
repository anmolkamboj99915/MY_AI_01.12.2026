def should_include_result(result):
    # =========================
    # BASIC VALIDATION
    # =========================
    if not isinstance(result, dict):
        return False

    # =========================
    # REQUIRED STRUCTURE CHECK
    # =========================
    file_path = result.get("file_path")
    imports = result.get("imports")

    if not isinstance(file_path, str) or not file_path:
        return False

    if not isinstance(imports, list):
        return False

    return True