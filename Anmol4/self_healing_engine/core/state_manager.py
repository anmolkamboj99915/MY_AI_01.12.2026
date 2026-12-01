import hashlib
import json


class StateManager:
    """
    PURPOSE:
    - Prevent infinite loops
    - Detect repeated states
    - Track progression

    DESIGN:
    - Hash-based tracking (fast + reliable)
    - Memory-efficient
    - Deterministic
    """

    def __init__(self, max_history=50):
        self.previous_hashes = []
        self.max_history = max_history
        self.history = []

    def _hash(self, value: str) -> str:
        try:
            value = "" if value is None else str(value)
            return hashlib.md5(value.encode("utf-8")).hexdigest()
        except Exception:
            return ""

    def hash_issues(self, issues):
        try:
            # ✅ deterministic + safe normalization
            normalized = json.dumps(issues, sort_keys=True, default=str)
            return self._hash(normalized)
        except Exception:
            # ✅ fallback to safe string hash (prevents collision bug)
            return self._hash(str(issues))

    def hash_code(self, code):
        return self._hash(code)

    def is_converged(self, code):
        h = self.hash_code(code)

        count = self.history.count(h)

        self.history.append(h)

        if count >= 1:
            return True

        if len(self.history) > self.max_history:
            self.history.pop(0)

        return False

    def is_repeated(self, code: str) -> bool:
        if not code:
            return False

        code_hash = self.hash_code(code)

        if code_hash in self.previous_hashes:
            return True

        self.previous_hashes.append(code_hash)

        if len(self.previous_hashes) > self.max_history:
            self.previous_hashes.pop(0)

        return False

    def reset(self):
        """
        Clear state (IMPORTANT for multi-file processing)
        """
        self.previous_hashes.clear()
        self.history.clear()