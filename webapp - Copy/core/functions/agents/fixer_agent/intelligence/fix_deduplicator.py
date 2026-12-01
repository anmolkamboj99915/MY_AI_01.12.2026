import hashlib
import threading
import json


class FixDeduplicator:
    """
    Prevents repeated application of the same fix.
    """

    MAX_HISTORY = 2000

    def __init__(self):
        self._lock = threading.Lock()
        self._history = set()
        self._order = []

    def _hash(self, fix, error_context):
        try:
            # 🔥 FIX: normalize to base error (aligned with RootCauseExtractor)
            norm_error = str(error_context or "").lower().strip()
            base_error = norm_error.split(":")[0].strip()

            if isinstance(fix, dict):
                try:
                    fix = json.loads(json.dumps(fix, sort_keys=True))
                except Exception:
                    pass

            try:
                fix_str = json.dumps(fix, sort_keys=True)
            except Exception:
                fix_str = str(fix)

            raw = f"{fix_str}::{base_error}"
            return hashlib.sha256(raw.encode("utf-8", errors="ignore")).hexdigest()

        except Exception:
            return None

    def is_duplicate(self, fix, error_context):
        key = self._hash(fix, error_context)
        if not key:
            return False

        with self._lock:
            return key in self._history

    def record(self, fix, error_context):
        key = self._hash(fix, error_context)
        if not key:
            return

        with self._lock:
            if key in self._history:
                return

            self._history.add(key)
            self._order.append(key)

            if len(self._order) > self.MAX_HISTORY:
                old = self._order.pop(0)
                self._history.discard(old)

    def filter(self, fixes, error_context):
        if not isinstance(fixes, list):
            return []

        unique = []

        for f in fixes:
            key = self._hash(f, error_context)
            if not key:
                continue

            with self._lock:
                if key in self._history:
                    continue

            unique.append(f)

        # 🔥 FIX: cap to prevent explosion
        return unique[:50]