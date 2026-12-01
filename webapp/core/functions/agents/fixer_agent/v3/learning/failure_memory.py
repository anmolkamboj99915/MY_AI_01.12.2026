import threading
import hashlib
import json


class FailureMemory:
    """
    Stores failure cases with context.
    """

    MAX_ENTRIES = 3000

    def __init__(self):
        self._lock = threading.Lock()
        self._data = []

    def _key(self, error_context, fix):
        try:
            norm_error = str(error_context or "").lower().strip()

            try:
                fix_str = json.dumps(fix, sort_keys=True)
            except Exception:
                fix_str = str(fix)

            raw = f"{norm_error}::{fix_str}"
        except Exception:
            raw = f"{str(error_context)}::{str(fix)}"

        # 🔒 ALWAYS return valid hash
        return hashlib.sha256(raw.encode("utf-8", errors="ignore")).hexdigest()

    def record(self, error_context, fix, reason):
        try:
            if not error_context or not fix:
                return

            key = self._key(error_context, fix)

            entry = {
                "_key": key,
                # 🔒 preserve more signal (not full lower collapse)
                "error": str(error_context).strip()[:500],
                "error_norm": str(error_context).lower().strip()[:500],
                "fix": fix,
                "fix_str": str(fix)[:2000],
                "reason": str(reason)[:500]
            }

            with self._lock:
                for item in self._data:
                    if item.get("_key") == key:
                        return

                self._data.append(entry)

                # 🔒 enforce per-error cap (true oldest)
                same_error = [
                    x for x in self._data
                    if x.get("error_norm") == entry["error_norm"]
                ]

                if len(same_error) > 50:
                    oldest = same_error[0]
                    self._data = [
                        x for x in self._data
                        if x.get("_key") != oldest.get("_key")
                    ]

                # 🔒 global cap
                if len(self._data) > self.MAX_ENTRIES:
                    self._data = self._data[-self.MAX_ENTRIES:]

        except Exception:
            pass

    def find_related_failures(self, error_context):
        if not isinstance(error_context, str):
            return []

        raw_error = error_context.strip()
        norm_error = raw_error.lower().strip()

        results = []

        try:
            with self._lock:
                for item in self._data:
                    item_error = item.get("error", "")
                    item_norm = item.get("error_norm", "")

                    if not item_error:
                        continue

                    base_a = norm_error.split(":")[0].strip()
                    base_b = item_norm.split(":")[0].strip()

                    if base_a == base_b:
                        results.append(item)
                    elif base_a in base_b or base_b in base_a:
                        results.append(item)

        except Exception:
            return []

        return results[:20]

    def get_failed_fixes(self, error_context):
        failures = self.find_related_failures(error_context)

        result = []

        for f in failures:
            fix = f.get("fix")
            if fix is None:
                continue

            try:
                fix_key = json.dumps(fix, sort_keys=True)
            except Exception:
                fix_key = str(fix)

            result.append(fix_key)

        return result

    def get_failure_reasons(self, error_context):
        failures = self.find_related_failures(error_context)

        return [
            f.get("reason")
            for f in failures
            if f.get("reason")
        ]