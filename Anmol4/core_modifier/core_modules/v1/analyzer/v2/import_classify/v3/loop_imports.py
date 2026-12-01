from .extract_module import extract_module
from .should_skip import should_skip
from .extract_root import extract_root
from .classify_root import classify_root


def process_imports(file_analysis, stdlib, external, internal):
    # =========================
    # VALIDATE INPUT
    # =========================
    if not isinstance(file_analysis, dict):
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

        root = extract_root(module)

        if not isinstance(root, str) or not root:
            continue

        classify_root(root, module, stdlib, external, internal)