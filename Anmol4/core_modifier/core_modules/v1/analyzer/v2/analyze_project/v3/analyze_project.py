from .loop_runner import run_module_loop


def analyze_project(module_to_path):
    # =========================
    # VALIDATE INPUT
    # =========================
    if not isinstance(module_to_path, dict):
        raise TypeError("module_to_path must be a dict")

    # ensure valid structure (strict but safe)
    for module, path in module_to_path.items():
        if not isinstance(module, str) or not module:
            raise TypeError(f"Invalid module key: {module}")
        if not isinstance(path, str) or not path:
            raise TypeError(f"Invalid path for module '{module}'")

    # =========================
    # EARLY EXIT
    # =========================
    if not module_to_path:
        return {}

    # =========================
    # ANALYSIS (ISOLATED CONTAINER)
    # =========================
    analysis = {}

    try:
        run_module_loop(module_to_path, analysis)
    except Exception as e:
        print(f"[PROJECT ANALYZE ERROR] {e}")

    return analysis