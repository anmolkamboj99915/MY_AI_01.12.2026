__all__ = [
    "CodegenDaemon",
    "EnhancementEngine",
    "RefactorEngine",
    "QueueManager"
]


def __getattr__(name):
    if name == "CodegenDaemon":
        try:
            from .codegen_daemon import CodegenDaemon
            return CodegenDaemon
        except Exception:
            raise AttributeError(f"{name} unavailable")

    if name == "EnhancementEngine":
        try:
            from .enhancement_engine import EnhancementEngine
            return EnhancementEngine
        except Exception:
            raise AttributeError(f"{name} unavailable")

    if name == "RefactorEngine":
        try:
            from .refactor_engine import RefactorEngine
            return RefactorEngine
        except Exception:
            raise AttributeError(f"{name} unavailable")

    if name == "QueueManager":
        try:
            from .queue_manager import QueueManager
            return QueueManager
        except Exception:
            raise AttributeError(f"{name} unavailable")

    raise AttributeError(f"module {__name__} has no attribute {name}")