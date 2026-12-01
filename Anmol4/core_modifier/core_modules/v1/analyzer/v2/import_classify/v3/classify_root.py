from .append_stdlib import append_stdlib
from .append_external import append_external
from .append_internal import append_internal


def classify_root(root, module, stdlib, external, internal):
    # =========================
    # VALIDATE INPUT
    # =========================
    if not isinstance(module, str) or not module:
        return

    if not isinstance(root, str) or not root:
        return

    # =========================
    # NORMALIZE
    # =========================
    root = root.strip()
    module = module.strip()

    # =========================
    # INTERNAL (project-style dotted path)
    # =========================
    if "." in module:
        append_internal(internal, module)
        return

    # =========================
    # STDLIB (expanded safe set)
    # =========================
    if root in {
        "os", "sys", "json", "re", "time", "math",
        "random", "datetime", "typing", "subprocess",
        "pathlib", "collections", "itertools", "functools",
        "threading", "multiprocessing", "asyncio", "logging",
        "shutil", "tempfile", "glob", "inspect", "traceback"
    }:
        append_stdlib(stdlib, module)
        return

    # =========================
    # EXTERNAL (fallback)
    # =========================
    append_external(external, module)