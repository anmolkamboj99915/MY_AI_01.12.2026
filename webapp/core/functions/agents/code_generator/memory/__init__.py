__all__ = [
    "CodeMemory",
    "PatternEngine",
    "MistakeEngine"
]


def __getattr__(name):
    try:
        if name == "CodeMemory":
            from .code_memory import CodeMemory
            globals()[name] = CodeMemory
            return CodeMemory

        if name == "PatternEngine":
            from .pattern_engine import PatternEngine
            globals()[name] = PatternEngine
            return PatternEngine

        if name == "MistakeEngine":
            from .mistake_engine import MistakeEngine
            globals()[name] = MistakeEngine
            return MistakeEngine

        raise AttributeError(f"module {__name__} has no attribute {name}")

    except Exception as e:
        raise AttributeError(f"Failed to import {name} → {e}")

