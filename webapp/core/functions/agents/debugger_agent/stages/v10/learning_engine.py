from core.functions.logging.logger import log_error


class LearningEngine:
    """
    Stage-10: Active Learning Engine

    Uses:
    - MistakeStore
    - PatternLearning

    Produces:
    - prioritized signals
    - injection hints
    """

    def __init__(self, mistake_store=None, pattern_learning=None):
        self.mistake_store = mistake_store
        self.pattern_learning = pattern_learning

    def build_signals(self):
        """
        Core intelligence output
        """
        try:
            signals = {
                "common_errors": [],
                "strong_patterns": [],
                "priority": []
            }

            # ---- COMMON ERRORS ----
            if self.mistake_store:
                try:
                    common = self.mistake_store.get_common(limit=10)
                except Exception:
                    common = []

                for item in common:
                    if not isinstance(item, dict):
                        continue

                    err = item.get("error")
                    freq = item.get("frequency", 0)

                    if not isinstance(err, str) or not err.strip():
                        continue

                    try:
                        freq = int(freq or 0)
                    except Exception:
                        freq = 0

                    signals["common_errors"].append({
                        "error": err,
                        "frequency": freq
                    })

            # ---- PATTERNS ----
            if self.pattern_learning:
                try:
                    patterns = self.pattern_learning.extract_patterns(limit=10)
                except Exception:
                    patterns = []

                for p in patterns:
                    if not isinstance(p, dict):
                        continue

                    err = p.get("error")
                    fix = p.get("fix")
                    freq = p.get("frequency", 0)

                    if not isinstance(err, str) or not err.strip():
                        continue
                    if not isinstance(fix, str) or not fix.strip():
                        continue

                    try:
                        freq = int(freq or 0)
                    except Exception:
                        freq = 0

                    signals["strong_patterns"].append({
                        "error": err,
                        "fix": fix,
                        "frequency": freq
                    })

            # ---- PRIORITY BUILD ----
            signals["priority"] = self._build_priority(signals)

            return signals

        except Exception as e:
            log_error(f"[LEARNING_ENGINE] Failed → {e}")
            return {
                "common_errors": [],
                "strong_patterns": [],
                "priority": []
            }

    def _build_priority(self, signals):
        """
        Rank most important recurring issues
        """
        try:
            priority = []

            for item in signals.get("common_errors", []):
                if not isinstance(item, dict):
                    continue

                freq = item.get("frequency", 0)
                try:
                    freq = int(freq or 0)
                except Exception:
                    freq = 0

                err = item.get("error")

                if freq >= 5:
                    priority.append({
                        "type": "high",
                        "error": err,
                        "frequency": freq
                    })
                elif freq >= 3:
                    priority.append({
                        "type": "medium",
                        "error": err,
                        "frequency": freq
                    })

            priority.sort(key=lambda x: x.get("frequency", 0), reverse=True)

            return priority[:10]

        except Exception:
            return []

    def build_injection_block(self):
        """
        Build string block for LLM / debugging context
        """
        try:
            signals = self.build_signals()

            lines = []

            for p in signals.get("strong_patterns", [])[:5]:
                if not isinstance(p, dict):
                    continue

                err = p.get("error")
                fix = p.get("fix")

                if isinstance(err, str) and err.strip() and isinstance(fix, str) and fix.strip():
                    lines.append(f"- {err.strip()} → FIX: {fix.strip()}")

            if not lines:
                return ""

            return (
                "LEARNED FIX PATTERNS (HIGH CONFIDENCE):\n\n"
                + "\n".join(lines)
            )

        except Exception as e:
            log_error(f"[LEARNING_ENGINE] Injection build failed → {e}")
            return ""