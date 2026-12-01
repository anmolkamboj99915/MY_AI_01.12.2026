from importlib import import_module
from .debugger_bridge import DebuggerBridge
from .reviewer_bridge import ReviewerBridge
from .feedback_loop import FeedbackLoop


__all__ = [
    "DebuggerBridge",
    "ReviewerBridge",
    "FeedbackLoop",
    "build_feedback_system",
]


# ✅ FIX: central mapping (no duplication)
_IMPORT_MAP = {
    "DebuggerBridge": ".debugger_bridge",
    "ReviewerBridge": ".reviewer_bridge",
    "FeedbackLoop": ".feedback_loop",
    "build_feedback_system": None,
}


def __getattr__(name):
    if name == "build_feedback_system":
        return build_feedback_system
    if name not in _IMPORT_MAP:
        raise AttributeError(f"module {__name__} has no attribute {name}")
    try:
        module_path = _IMPORT_MAP[name]
        module = import_module(module_path, package=__name__)
        obj = getattr(module, name)
        globals()[name] = obj
        return obj
    except Exception as e:
        raise AttributeError(f"Failed to import {name} → {e}")


# ✅ FIX: central builder (connects Debugger + Reviewer + FeedbackLoop)
def build_feedback_system(agent_bus=None):
    try:
        DebuggerBridge = __getattr__("DebuggerBridge")
        ReviewerBridge = __getattr__("ReviewerBridge")
        FeedbackLoop = __getattr__("FeedbackLoop")

        debugger = DebuggerBridge(agent_bus=agent_bus)
        reviewer = ReviewerBridge(agent_bus=agent_bus)

        feedback = FeedbackLoop(
            debugger_bridge=debugger,
            reviewer_bridge=reviewer,
            bus=agent_bus
        )

        return feedback

    except Exception as e:
        try:
            from core.functions.logging.logger import log_error
            log_error(f"[COLLAB] Feedback system build failed → {e}")
        except Exception:
            pass
        return None




# def build_feedback_system(agent_bus=None):
#     debugger = DebuggerBridge(agent_bus=agent_bus)
#     reviewer = ReviewerBridge(agent_bus=agent_bus)

#     return FeedbackLoop(
#         debugger_bridge=debugger,
#         reviewer_bridge=reviewer,
#         bus=agent_bus
#     )