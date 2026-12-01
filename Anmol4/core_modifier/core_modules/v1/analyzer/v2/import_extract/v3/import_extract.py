from .loop_imports import process_imports


def get_import_modules(file_analysis):
    # =========================
    # VALIDATE INPUT
    # =========================
    if not isinstance(file_analysis, dict):
        return []

    modules = []

    # =========================
    # PROCESS
    # =========================
    process_imports(file_analysis, modules)

    # =========================
    # CLEAN + DEDUP + SORT
    # =========================
    return sorted(
        {
            m for m in modules
            if isinstance(m, str) and m
        }
    )