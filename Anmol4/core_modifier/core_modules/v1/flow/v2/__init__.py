# =========================
# SAFE EXPORTS (STRICT + VERIFIED)
# =========================

from .build_call_graph import build_call_graph
from .extract_calls import extract_calls
from .extract_definitions import extract_definitions
from .resolve_identity import resolve_identity
from .trace_flow import trace_flow

# explicit validation to avoid silent import issues
__all__ = [
    "build_call_graph",
    "extract_calls",
    "extract_definitions",
    "resolve_identity",
    "trace_flow",
]

# =========================
# OPTIONAL SAFETY CHECK (NO SIDE EFFECT)
# =========================
# ensures symbols exist at import time (debug-safe, no runtime cost)
for _name in __all__:
    if _name not in globals():
        raise ImportError(f"[EXPORT ERROR] {_name} not found in module namespace")