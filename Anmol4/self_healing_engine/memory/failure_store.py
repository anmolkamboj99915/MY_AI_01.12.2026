from collections import OrderedDict
from core.logger import log_error
import json


class FailureStore:
    """
    PURPOSE:
    - Store failed (issue, fix) pairs
    - Prevent repeating bad fixes
    - Enable learning from failures

    DESIGN:
    - Uses normalized hashing (deterministic)
    - Lightweight in-memory store

    GUARANTEE:
    - Never raises exception
    - Fast lookup
    """

    def __init__(self, max_size: int = 200):
        self.failures = OrderedDict()
        self.max_size = max_size

    # -----------------------------------
    # ADD FAILURE
    # -----------------------------------
    def add(self, issue, fix):
        try:
            key = self._make_key(issue, fix)
            if not key:
                return

            if key in self.failures:
                # refresh recency
                self.failures.pop(key)

            self.failures[key] = True

            if len(self.failures) > self.max_size:
                self.failures.popitem(last=False)  # remove oldest

        except Exception as e:
            log_error(f"[FAILURE_STORE] Add failed: {e}")

    # -----------------------------------
    # CHECK BAD FIX
    # -----------------------------------
    def is_bad_fix(self, issue, fix) -> bool:
        try:
            key = self._make_key(issue, fix)
            if not key:
                return False

            if key in self.failures:
                # refresh recency
                self.failures.pop(key)
                self.failures[key] = True
                return True
            return False

        except Exception:
            return False

    # -----------------------------------
    # INTERNAL NORMALIZATION
    # -----------------------------------
    def _make_key(self, issue, fix) -> str:
        try:
            issue_str = json.dumps(issue, sort_keys=True, default=str)
            fix_str = json.dumps(fix, sort_keys=True, default=str)

            return issue_str + "::" + fix_str

        except Exception:
            return None