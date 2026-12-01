import threading
from collections import defaultdict
from core.functions.logging.logger import log_error


class FixSuccessTracker:
    """
    Stage-22: Fix Success Tracker

    Purpose:
    - Track success/failure of fixes across runs
    - Provide reliability score per fix
    - Help downstream systems (ranking, evolution)

    Structure:
    {
        fix_key: {
            "success": int,
            "fail": int,
            "total": int
        }
    }
    """

    def __init__(self, max_items=3000):
        self.max_items = max(int(max_items), 500)
        self._data = defaultdict(lambda: {
            "success": 0,
            "fail": 0,
            "total": 0
        })
        self._lock = threading.RLock()

    # =========================
    # PUBLIC API
    # =========================

    def record(self, errors, fixes, success=True):
        try:
            if not isinstance(fixes, list):
                return

            with self._lock:
                for fix in fixes:
                    key = self._fix_key(fix)
                    if not key:
                        continue

                    entry = self._data[key]

                    entry["total"] += 1
                    if success:
                        entry["success"] += 1
                    else:
                        entry["fail"] += 1

            self._trim()

        except Exception as e:
            log_error(f"[FIX_TRACKER] record failed → {e}")

    def get_score(self, fix):
        """
        Return reliability score for a fix (0 → 1)
        """
        try:
            key = self._fix_key(fix)
            if not key:
                return 0

            with self._lock:
                entry = self._data.get(key)
                if not entry:
                    return 0

                return self._success_rate(entry)

        except Exception as e:
            log_error(f"[FIX_TRACKER] get_score failed → {e}")
            return 0

    def get_stats(self, fix):
        """
        Return detailed stats
        """
        try:
            key = self._fix_key(fix)
            if not key:
                return {}

            with self._lock:
                return dict(self._data.get(key, {}))

        except Exception:
            return {}

    def boost_fixes(self, fixes):
        """
        Adjust confidence of fixes based on past success
        """
        try:
            if not isinstance(fixes, list):
                return fixes

            enhanced = []

            with self._lock:
                for fix in fixes:
                    if not isinstance(fix, dict):
                        continue

                    key = self._fix_key(fix)
                    if not key:
                        enhanced.append(fix)
                        continue

                    stats = self._data.get(key)
                    if not stats:
                        enhanced.append(fix)
                        continue

                    success_rate = self._success_rate(stats)

                    new_fix = dict(fix)

                    # 🔥 Adjust confidence
                    base_conf = new_fix.get("confidence", 50)

                    if success_rate > 0.8:
                        base_conf += 10
                    elif success_rate < 0.3:
                        base_conf -= 15

                    new_fix["confidence"] = max(0, min(100, base_conf))
                    new_fix["success_rate"] = success_rate

                    enhanced.append(new_fix)

            return enhanced

        except Exception as e:
            log_error(f"[FIX_TRACKER] boost failed → {e}")
            return fixes

    def size(self):
        try:
            return len(self._data)
        except Exception:
            return 0

    # =========================
    # INTERNAL
    # =========================

    def _fix_key(self, fix):
        try:
            if isinstance(fix, dict):
                code = fix.get("fix") or fix.get("code")
            else:
                code = fix

            if not isinstance(code, str):
                return ""

            return code.strip()[:200]

        except Exception:
            return ""

    def _success_rate(self, stats):
        try:
            total = stats.get("total", 0)
            success = stats.get("success", 0)

            if total == 0:
                return 0

            return success / total

        except Exception:
            return 0

    def _trim(self):
        try:
            with self._lock:
                if len(self._data) <= self.max_items:
                    return

                items = list(self._data.items())
                items.sort(key=lambda x: x[1].get("total", 0))

                remove_count = int(len(items) * 0.25)

                for i in range(remove_count):
                    key = items[i][0]
                    self._data.pop(key, None)

        except Exception as e:
            log_error(f"[FIX_TRACKER] trim failed → {e}")