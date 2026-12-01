def build_result(stdlib, external, internal):
    # =========================
    # NORMALIZE INPUTS
    # =========================
    stdlib = stdlib if isinstance(stdlib, list) else []
    external = external if isinstance(external, list) else []
    internal = internal if isinstance(internal, list) else []

    # =========================
    # CLEAN + DEDUP + SORT
    # =========================
    def _clean(values):
        return sorted(
            {
                v for v in values
                if isinstance(v, str) and v
            }
        )

    return {
        "stdlib": _clean(stdlib),
        "external": _clean(external),
        "internal": _clean(internal)
    }