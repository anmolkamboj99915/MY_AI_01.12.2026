from .print_module_header import print_module_header
from .print_imports import print_imports
from .print_used_names import print_used_names
from .print_dead_imports import print_dead_imports
from .print_functions import print_functions
from .print_classes import print_classes
from .print_spacing import print_spacing


def iterate_limited_modules(analysis, limit):
    # =========================
    # VALIDATE INPUT
    # =========================
    if not isinstance(analysis, dict):
        raise TypeError("analysis must be a dict")

    if not isinstance(limit, int):
        raise TypeError("limit must be an integer")

    if limit <= 0:
        return

    # =========================
    # ITERATION (ONLY VALID ITEMS)
    # =========================
    count = 0

    for module, data in analysis.items():
        if count >= limit:
            break

        if not isinstance(data, dict):
            continue

        print_module_header(module)
        print_imports(data)
        print_used_names(data)
        print_dead_imports(data)
        print_functions(data)
        print_classes(data)
        print_spacing()

        count += 1