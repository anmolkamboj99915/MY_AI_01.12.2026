from .process_single_module import process_single_module
from .should_include_result import should_include_result
from .add_to_analysis import add_to_analysis


def run_module_loop(module_to_path, analysis):
    # =========================
    # VALIDATE INPUT
    # =========================
    if not isinstance(module_to_path, dict):
        return

    if not isinstance(analysis, dict):
        return

    # =========================
    # PROCESS LOOP
    # =========================
    for module, file_path in module_to_path.items():

        if not isinstance(module, str) or not module:
            continue

        if not isinstance(file_path, str) or not file_path:
            continue

        try:
            result = process_single_module(file_path, module)
        except Exception as e:
            print(f"[ANALYZE ERROR] {module} → {e}")
            continue

        # =========================
        # FILTER + STORE
        # =========================
        if should_include_result(result):
            add_to_analysis(analysis, module, result)