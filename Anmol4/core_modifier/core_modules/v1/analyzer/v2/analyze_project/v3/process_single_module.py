import os
from ...analyze_file import analyze_file


def process_single_module(file_path, module):
    # =========================
    # VALIDATE INPUT
    # =========================
    if not isinstance(file_path, str) or not file_path:
        return None

    if not isinstance(module, str) or not module:
        return None

    # =========================
    # FILE CHECK (STRICT FILE ONLY)
    # =========================
    if not os.path.isfile(file_path):
        print(f"[SKIPPED - NOT FOUND] {file_path}")
        return None

    # =========================
    # ANALYZE
    # =========================
    try:
        result = analyze_file(file_path, module)

        # ensure downstream consistency
        if not isinstance(result, dict):
            return None

        return result

    except Exception as e:
        print(f"[PROCESS ERROR] {module} → {e}")
        return None