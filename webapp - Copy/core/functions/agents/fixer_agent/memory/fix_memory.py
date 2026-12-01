import threading
import hashlib
import json


class FixMemory:
    """
    Stores past fixes and their outcomes.
    Enables:
    - pattern reuse
    - failure avoidance

    NOTE:
    - lightweight memory (complements FailureMemory, not replaces it)
    """

    _MAX_ENTRIES = 5000

    def __init__(self):
        self._lock = threading.Lock()
        self._store = []

    # ---------------- INTERNAL ----------------

    def _key(self, error, fix):
        try:
            raw = f"{str(error)}::{json.dumps(fix, sort_keys=True, default=str)}"
        except Exception:
            raw = f"{str(error)}::{str(fix)}"
        return hashlib.sha256(raw.encode("utf-8", errors="ignore")).hexdigest()

    # ---------------- WRITE ----------------

    def add(self, error, fix, success):
        """
        :param error: error string
        :param fix: structured fix (dict or str)
        :param success: bool
        """
        if not error or fix is None:
            return

        try:
            record = {
                "_key": self._key(error, fix),
                "error": str(error).lower().strip()[:500],
                "fix": fix,
                "fix_str": str(fix)[:2000],
                "success": bool(success)
            }

            with self._lock:
                # 🔒 prevent duplicates
                for item in self._store:
                    if item.get("_key") == record["_key"]:
                        return

                self._store.append(record)

                # 🔒 enforce memory cap
                if len(self._store) > self._MAX_ENTRIES:
                    self._store = self._store[-self._MAX_ENTRIES:]

        except Exception:
            pass

    # ---------------- READ ----------------

    def find_similar(self, error):
        """
        :param error: error string
        :return: list of matching records
        """
        if not error or not isinstance(error, str):
            return []

        error_lower = error.lower().strip()
        results = []

        try:
            with self._lock:
                for item in self._store:
                    base_a = error_lower.split(":")[0]
                    base_b = item["error"].split(":")[0]

                    if base_a == base_b or base_a in base_b or base_b in base_a:
                        results.append(item)

        except Exception:
            return []

        return results[:20]

    def get_successful_fixes(self, error):
        """
        Return only successful fixes for similar errors
        """
        matches = self.find_similar(error)

        return [
            m["fix"]
            for m in matches
            if m.get("success") is True
        ]

    def get_failed_fixes(self, error):
        """
        Return failed fixes (to avoid reuse)
        """
        matches = self.find_similar(error)

        return [
            m["fix"]
            for m in matches
            if m.get("success") is False
        ]

    # ---------------- STATS ----------------

    def stats(self):
        """
        Basic memory stats
        """
        try:
            with self._lock:
                total = len(self._store)
                success = sum(1 for x in self._store if x["success"])
                failed = total - success

            return {
                "total": total,
                "success": success,
                "failed": failed
            }
        except Exception:
            return {
                "total": 0,
                "success": 0,
                "failed": 0
            }