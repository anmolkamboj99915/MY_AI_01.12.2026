from .print_header import print_header
from .print_total_files import print_total_files
from .loop_limiter import iterate_limited_modules


def debug_analysis(analysis, limit=3):
    # =========================
    # VALIDATE INPUT
    # =========================
    if not isinstance(analysis, dict):
        raise TypeError("analysis must be a dict")

    if not isinstance(limit, int):
        raise TypeError("limit must be an integer")

    if limit <= 0:
        limit = 0

    # =========================
    # DEBUG OUTPUT
    # =========================
    print_header()
    print_total_files(analysis)

    if limit == 0:
        return

    iterate_limited_modules(analysis, limit)