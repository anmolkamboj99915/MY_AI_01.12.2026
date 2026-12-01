import threading
from core.functions.logging.logger import log_error


class PatternLearning:
    """
    Lightweight pattern extraction layer over MistakeStore

    Purpose:
    - Detect repeating error → fix relationships
    - Promote strong patterns for reuse
    - Provide signals for Debugger + CodeGenerator

    NOTE:
    - Does NOT persist directly (MistakeStore handles storage)
    """

    def __init__(self, mistake_store=None):
        self.mistake_store = mistake_store
        self._lock = threading.Lock()

    def extract_patterns(self, limit=10, min_frequency=2):
        try:
            if not self.mistake_store:
                return []

            with self._lock:
                data = self.mistake_store.get_common(
                    limit=min(limit * 5, 200)
                )

            patterns = []
            seen = set()

            for item in data:
                if not isinstance(item, dict):
                    continue

                freq = item.get("frequency", 0)
                error = item.get("error")
                fix = item.get("fix")

                if freq < min_frequency:
                    continue

                if not isinstance(error, str) or not error.strip():
                    continue

                if not isinstance(fix, str) or not fix.strip():
                    continue

                norm_error = error.strip()
                norm_fix = fix.strip()

                key = (norm_error.lower(), norm_fix.lower())

                if key in seen:
                    continue
                seen.add(key)

                patterns.append({
                    "error": norm_error,
                    "fix": norm_fix,
                    "frequency": freq
                })

            patterns = sorted(
                patterns,
                key=lambda x: x.get("frequency", 0),
                reverse=True
            )

            return patterns[:limit]

        except Exception as e:
            log_error(f"[PATTERN_LEARNING] extract failed → {e}")
            return []

    def build_injection_block(self, limit=8):
        try:
            patterns = self.extract_patterns(limit=limit)

            if not patterns:
                return ""

            lines = []

            for p in patterns:
                err = p.get("error")
                fix = p.get("fix")

                if err and fix:
                    lines.append(f"- {err} → FIX: {fix}")

            if not lines:
                return ""

            return (
                "LEARNED DEBUGGER FIX PATTERNS:\n\n"
                + "\n".join(lines)
            )

        except Exception as e:
            log_error(f"[PATTERN_LEARNING] block build failed → {e}")
            return ""

    def get_signals(self):
        try:
            patterns = self.extract_patterns(limit=5)

            top_freq = max(
                [p.get("frequency", 0) for p in patterns],
                default=0
            )

            return {
                "pattern_count": len(patterns),
                "has_strong_patterns": top_freq >= 3,
                "top_frequency": top_freq
            }

        except Exception as e:
            log_error(f"[PATTERN_LEARNING] signal failed → {e}")
            return {
                "pattern_count": 0,
                "has_strong_patterns": False,
                "top_frequency": 0
            }