try:
    from .fixer_agent import FixerAgent
except Exception:
    # 🔒 prevent hard crash during partial initialization
    FixerAgent = None

__all__ = ["FixerAgent"]