import threading
from collections import defaultdict
from core.functions.logging.logger import log_error


class PatternGraph:
    """
    Stage-22: Pattern Graph (Core Learning Brain)

    Purpose:
    - Learn relationships between:
        error → fix → success
    - Track which fixes work best for which errors
    - Enable retrieval of best-known fixes

    Structure:
    {
        error_key: {
            fix_key: {
                "count": int,
                "success": int
            }
        }
    }
    """

    def __init__(self, max_patterns=3000):
        self.max_patterns = max(int(max_patterns), 500)

        self._graph = defaultdict(dict)
        self._lock = threading.RLock()

    # =========================
    # PUBLIC API
    # =========================

    def update(self, errors, fixes, success=True):
        """
        Learn from a debugging cycle
        """
        try:
            if not isinstance(errors, list) or not isinstance(fixes, list):
                return

            error_keys = []
            for e in errors:
                key = self._error_key(e)
                if key:
                    error_keys.append(key)

            fix_keys = []
            for f in fixes:
                key = self._fix_key(f)
                if key:
                    fix_keys.append(key)

            if not error_keys or not fix_keys:
                return

            with self._lock:
                for e_key in error_keys:
                    for f_key in fix_keys:
                        node = self._graph[e_key].get(f_key)

                        if not node:
                            self._graph[e_key][f_key] = {
                                "count": 1,
                                "success": 1 if success else 0
                            }
                        else:
                            node["count"] += 1
                            if success:
                                node["success"] += 1

            self._trim()

        except Exception as e:
            log_error(f"[PATTERN_GRAPH] update failed → {e}")

    def get_best_fixes(self, error, top_k=3):
        """
        Retrieve best fixes for a given error
        """
        try:
            e_key = self._error_key(error)
            if not e_key:
                return []

            with self._lock:
                fix_map = self._graph.get(e_key, {})
                if not fix_map:
                    return []

                scored = []

                for fix_key, stats in fix_map.items():
                    score = self._score(stats)
                    scored.append({
                        "fix": fix_key,
                        "score": score,
                        "usage": stats.get("count", 0),
                        "success_rate": self._success_rate(stats)
                    })

                scored.sort(key=lambda x: x["score"], reverse=True)

                return scored[:top_k]

        except Exception as e:
            log_error(f"[PATTERN_GRAPH] retrieval failed → {e}")
            return []

    def size(self):
        try:
            return len(self._graph)
        except Exception:
            return 0

    # =========================
    # INTERNAL
    # =========================

    def _error_key(self, err):
        try:
            if isinstance(err, dict):
                msg = err.get("message") or err.get("error")
            else:
                msg = err

            if not isinstance(msg, str):
                return ""

            return msg.lower().strip()[:200]

        except Exception:
            return ""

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

    def _score(self, stats):
        """
        Score = success_rate + usage_weight
        """
        try:
            success_rate = self._success_rate(stats)
            usage = stats.get("count", 0)

            return (success_rate * 0.7) + (min(usage / 10, 1) * 0.3)

        except Exception:
            return 0

    def _success_rate(self, stats):
        try:
            count = stats.get("count", 0)
            success = stats.get("success", 0)

            if count == 0:
                return 0

            return success / count

        except Exception:
            return 0

    def _trim(self):
        try:
            with self._lock:
                if len(self._graph) <= self.max_patterns:
                    return

                items = []

                for e_key, fixes in self._graph.items():
                    total = sum(v.get("count", 0) for v in fixes.values())
                    items.append((e_key, total))

                items.sort(key=lambda x: x[1])

                remove_count = int(len(items) * 0.25)

                for i in range(remove_count):
                    key = items[i][0]
                    self._graph.pop(key, None)

        except Exception as e:
            log_error(f"[PATTERN_GRAPH] trim failed → {e}")