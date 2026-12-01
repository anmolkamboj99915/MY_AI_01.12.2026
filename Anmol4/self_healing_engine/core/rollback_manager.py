from core.logger import log_error


class RollbackManager:
    """
    PURPOSE:
    - Provide safe rollback mechanism
    - Protect system from bad patches
    - Enable recovery after failed test/validation

    DESIGN:
    - Stack-based version control
    - Supports multiple rollback levels
    - Lightweight (in-memory)

    GUARANTEE:
    - Never raises exception
    - Always returns safe code or None
    """

    def __init__(self, max_history: int = 20):
        self.stack = []
        self.max_history = max_history

    # -----------------------------------
    # SAVE STATE
    # -----------------------------------
    def save(self, code: str):
        if not code or not isinstance(code, str):
            return

        try:
            if self.stack and self.stack[-1] == code:
                return

            self.stack.append(code)

            # prevent memory overflow
            if len(self.stack) > self.max_history:
                self.stack.pop(0)

        except Exception as e:
            log_error(f"[ROLLBACK] Save failed: {e}")

    # -----------------------------------
    # ROLLBACK LAST STATE
    # -----------------------------------
    def rollback(self) -> str:
        try:
            if len(self.stack) < 2:
                return self.stack[0] if self.stack else None

            # remove current state
            self.stack.pop()

            # return previous stable state
            return self.stack[-1]

        except Exception as e:
            log_error(f"[ROLLBACK] Rollback failed: {e}")
            return None

    # -----------------------------------
    # PEEK LAST STATE (NO POP)
    # -----------------------------------
    def peek(self) -> str:
        try:
            if not self.stack:
                return None
            return self.stack[-1]
        except Exception:
            return None

    # -----------------------------------
    # CLEAR HISTORY
    # -----------------------------------
    def clear(self):
        try:
            self.stack.clear()
        except Exception as e:
            log_error(f"[ROLLBACK] Clear failed: {e}")

    # -----------------------------------
    # SIZE (DEBUG / MONITORING)
    # -----------------------------------
    def size(self) -> int:
        try:
            return len(self.stack)
        except Exception:
            return 0