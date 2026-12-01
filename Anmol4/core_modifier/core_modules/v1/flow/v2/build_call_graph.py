import ast
import os

from .extract_definitions import extract_definitions
from .extract_calls import extract_calls


def build_call_graph(module_to_path):
    # =========================
    # VALIDATE INPUT
    # =========================
    if not isinstance(module_to_path, dict):
        raise TypeError("module_to_path must be a dict")

    call_graph = {}
    definitions = {}

    # =========================
    # MAIN LOOP
    # =========================
    for module, file_path in module_to_path.items():

        if not isinstance(module, str) or not module.strip():
            continue

        if not isinstance(file_path, str) or not file_path.strip():
            continue

        if not os.path.isfile(file_path):
            continue

        # =========================
        # READ SOURCE
        # =========================
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                source = f.read()
        except OSError:
            continue

        if not isinstance(source, str) or not source.strip():
            continue

        # =========================
        # PARSE AST
        # =========================
        try:
            tree = ast.parse(source)
        except Exception:
            continue

        # =========================
        # DEFINITIONS
        # =========================
        defs = extract_definitions(tree, module)
        if isinstance(defs, dict):
            functions = defs.get("functions")
            classes = defs.get("classes")

            if isinstance(functions, dict):
                definitions.update(functions)

            if isinstance(classes, dict):
                definitions.update(classes)

        # =========================
        # CALLS
        # =========================
        calls = extract_calls(tree, module)
        if not isinstance(calls, dict):
            continue

        caller_set = call_graph.setdefault(module, set())

        for call_data in calls.values():
            if not isinstance(call_data, dict):
                continue

            name = call_data.get("name")
            if not isinstance(name, str) or not name:
                continue

            # =========================
            # FIX: normalize call name to full module path
            # =========================
            if "." not in name:
                name = f"{module}.{name}"

            caller_set.add(name)

    # =========================
    # OUTPUT (KEEP SETS)
    # =========================
    return {
        "call_graph": call_graph,
        "definitions": definitions
    }