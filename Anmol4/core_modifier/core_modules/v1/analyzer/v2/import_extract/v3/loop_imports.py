from .extract_module import extract_module
from .should_skip import should_skip
from .append_module import append_module


def process_imports(file_analysis, modules):
    # =========================
    # VALIDATE INPUT
    # =========================
    if not isinstance(file_analysis, dict):
        return

    if not isinstance(modules, list):
        return

    imports = file_analysis.get("imports")

    if not isinstance(imports, (list, tuple)):
        return

    # =========================
    # PROCESS LOOP
    # =========================
    for imp in imports:
        module = extract_module(imp)

        if should_skip(module):
            continue

        append_module(modules, module)