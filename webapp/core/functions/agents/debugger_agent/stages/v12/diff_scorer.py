from core.functions.logging.logger import log_error


class DiffScorer:
    """
    Stage-12: Diff Scoring Engine

    Evaluates quality of code changes.

    Input:
    - diff_data from DiffEngine:
        {
            "diff": "...",
            "changes": [...],
            "summary": {
                "added_lines": int,
                "removed_lines": int,
                "total_changes": int
            }
        }

    Output:
        {
            "score": 0-100,
            "risk": "low" | "medium" | "high",
            "quality": "poor" | "moderate" | "good",
            "signals": {...}
        }
    """

    def score(self, diff_data):
        try:
            if not isinstance(diff_data, dict):
                return self._fallback()

            changes = diff_data.get("changes")
            if not isinstance(changes, list):
                changes = []
            summary = diff_data.get("summary")
            if not isinstance(summary, dict):
                summary = {}

            def _safe_int(v):
                try:
                    return int(v)
                except Exception:
                    return 0

            added = _safe_int(summary.get("added_lines", 0))
            removed = _safe_int(summary.get("removed_lines", 0))
            total = _safe_int(summary.get("total_changes", 0))

            # -----------------------------
            # Base score
            # -----------------------------
            score = 50

            # -----------------------------
            # Size-based scoring
            # -----------------------------
            if total == 0:
                score -= 30  # no real change
            elif total < 3:
                score -= 10  # too small (likely ineffective)
            elif total < 20:
                score += 10  # ideal range
            elif total < 100:
                score += 5   # acceptable
            else:
                score -= 15  # too large → risky

            # -----------------------------
            # Change content analysis
            # -----------------------------
            signals = {
                "imports_added": 0,
                "logic_changes": 0,
                "comments_added": 0,
                "suspicious": 0
            }

            for c in changes:
                if not isinstance(c, dict):
                    continue

                content = str(c.get("content") or "").strip().lower()

                if not content:
                    continue

                if content.startswith("import ") or content.startswith("from "):
                    signals["imports_added"] += 1

                elif content.startswith("#"):
                    signals["comments_added"] += 1

                elif any(k in content for k in ["def ", "class ", "return ", "="]):
                    signals["logic_changes"] += 1

                if any(k in content for k in [
                    "fix manually",
                    "todo",
                    "hack",
                    "temporary"
                ]):
                    signals["suspicious"] += 1

            # -----------------------------
            # Apply signal-based scoring
            # -----------------------------
            if signals["logic_changes"] > 0:
                score += 15

            if signals["imports_added"] > 0:
                score += 10

            if signals["comments_added"] > 3:
                score -= 5  # too much noise

            if signals["suspicious"] > 0:
                score -= 20

            # -----------------------------
            # Balance added vs removed
            # -----------------------------
            if removed > (added * 2 if added > 0 else 0):
                score -= 10  # destructive change

            if added > (removed * 3 if removed > 0 else 0):
                score -= 5  # too much injection

            # -----------------------------
            # Normalize score
            # -----------------------------
            score = max(0, min(100, score))

            # -----------------------------
            # Risk classification
            # -----------------------------
            if total > 80 or signals["suspicious"] > 0:
                risk = "high"
            elif total > 25:
                risk = "medium"
            else:
                risk = "low"

            # -----------------------------
            # Quality classification
            # -----------------------------
            if score >= 75:
                quality = "good"
            elif score >= 50:
                quality = "moderate"
            else:
                quality = "poor"

            return {
                "score": score,
                "risk": risk,
                "quality": quality,
                "signals": signals,
                "summary": {
                    "added": added,
                    "removed": removed,
                    "total": total
                }
            }

        except Exception as e:
            log_error(f"[DIFF_SCORER] Failed → {e}")
            return self._fallback()

    # -----------------------------
    # Safe fallback
    # -----------------------------
    def _fallback(self):
        return {
            "score": 0,
            "risk": "unknown",
            "quality": "poor",
            "signals": {},
            "summary": {}
        }