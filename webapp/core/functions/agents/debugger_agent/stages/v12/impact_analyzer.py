from core.functions.logging.logger import log_error


class ImpactAnalyzer:
    """
    Stage-12: Impact Analyzer

    Evaluates how much a patch actually affects system behavior.

    Input:
        classified_changes = [
            {
                "type": "added",
                "content": "...",
                "category": "logic_change",
                "confidence": int
            }
        ]

        diff_summary = {
            "added": int,
            "removed": int,
            "total": int
        }

    Output:
        {
            "impact": "low" | "medium" | "high",
            "meaningful": bool,
            "risk_level": "low" | "medium" | "high",
            "signals": {...}
        }
    """

    def analyze(self, classified_changes, diff_summary=None):
        try:
            if not isinstance(classified_changes, list):
                return self._fallback()

            diff_summary = diff_summary if isinstance(diff_summary, dict) else {}

            try:
                total_changes = int(diff_summary.get("total", 0))
            except Exception:
                total_changes = 0

            signals = {
                "logic_changes": 0,
                "bug_fixes": 0,
                "imports": 0,
                "comments": 0,
                "refactors": 0,
                "suspicious": 0,
                "unknown": 0
            }

            # -----------------------------
            # Count signals
            # -----------------------------
            for item in classified_changes:
                if not isinstance(item, dict):
                    continue

                raw_category = item.get("category")
                category = raw_category.lower() if isinstance(raw_category, str) else ""

                if category == "logic_change":
                    signals["logic_changes"] += 1

                elif category == "bug_fix":
                    signals["bug_fixes"] += 1

                elif category == "import_fix":
                    signals["imports"] += 1

                elif category == "comment":
                    signals["comments"] += 1

                elif category == "refactor":
                    signals["refactors"] += 1

                elif category == "suspicious":
                    signals["suspicious"] += 1

                else:
                    signals["unknown"] += 1

            # -----------------------------
            # Determine meaningful change
            # -----------------------------
            meaningful = (
                signals["logic_changes"] > 0
                or signals["bug_fixes"] > 0
            )

            # -----------------------------
            # Impact Level
            # -----------------------------
            if signals["logic_changes"] > 5 or total_changes > 50:
                impact = "high"
            elif signals["logic_changes"] > 0 or signals["bug_fixes"] > 0:
                impact = "medium"
            else:
                impact = "low"

            # -----------------------------
            # Risk Level
            # -----------------------------
            if signals["suspicious"] > 0 or total_changes > 80:
                risk = "high"
            elif total_changes > 25:
                risk = "medium"
            else:
                risk = "low"

            # -----------------------------
            # Noise penalty adjustment
            # -----------------------------
            if signals["comments"] > signals["logic_changes"] * 2:
                meaningful = False
                if impact == "medium":
                    impact = "low"

            return {
                "impact": impact,
                "meaningful": meaningful,
                "risk_level": risk,
                "signals": signals,
                "summary": {
                    "total_changes": total_changes
                }
            }

        except Exception as e:
            log_error(f"[IMPACT_ANALYZER] Failed → {e}")
            return self._fallback()

    # -----------------------------
    # Safe fallback
    # -----------------------------
    def _fallback(self):
        return {
            "impact": "low",
            "meaningful": False,
            "risk_level": "unknown",
            "signals": {},
            "summary": {}
        }