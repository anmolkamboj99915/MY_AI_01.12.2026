from .loop_imports import process_imports
from .build_result import build_result


def classify_imports(file_analysis):
    # =========================
    # VALIDATE INPUT
    # =========================
    if not isinstance(file_analysis, dict):
        return build_result([], [], [])

    stdlib = []
    external = []
    internal = []

    # =========================
    # PROCESS
    # =========================
    process_imports(file_analysis, stdlib, external, internal)

    # =========================
    # RESULT (CLEANED INSIDE)
    # =========================
    return build_result(stdlib, external, internal)