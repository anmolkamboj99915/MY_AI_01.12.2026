from core.functions.logging.logger import log_info, log_error
import copy

class FeedbackIntegrator:
    """
    Stage-4 Feedback Integrator

    Connects:
    - Generator feedback (debugger + reviewer)
    - Planner refinement
    - Memory learning signals

    Purpose:
    - Convert raw feedback → structured planner improvements
    - Enable Planner ↔ Generator feedback loop
    """

    def __init__(self):
        pass

    # ---------------------------
    # SAFETY HELPERS
    # ---------------------------

    def _safe_list(self, value):
        return value if isinstance(value, list) else []

    def _safe_dict(self, value):
        return value if isinstance(value, dict) else {}

    def _normalize_text(self, items):
        return [
            str(i).strip()
            for i in items
            if isinstance(i, str) and i.strip()
        ]

    # ---------------------------
    # CORE: FEEDBACK EXTRACTION
    # ---------------------------

    def extract_learning_signals(self, feedback):
        """
        Extract structured signals from feedback loop
        """
        try:
            feedback = self._safe_dict(feedback)

            issues = self._normalize_text(feedback.get("issues", []))
            fixes = self._normalize_text(feedback.get("fixes", []))
            improvements = self._normalize_text(feedback.get("improvements", []))
            suggestions = self._normalize_text(feedback.get("suggestions", []))

            signals = []

            for i in issues:
                signals.append({
                    "type": "issue",
                    "content": i
                })

            for f in fixes:
                signals.append({
                    "type": "fix",
                    "content": f
                })

            for imp in improvements:
                signals.append({
                    "type": "improvement",
                    "content": imp
                })

            for s in suggestions:
                signals.append({
                    "type": "suggestion",
                    "content": s
                })

            return signals[:20]

        except Exception as e:
            log_error(f"[FEEDBACK_INTEGRATOR] Signal extraction failed → {e}")
            return []

    # ---------------------------
    # PLANNER REFINEMENT
    # ---------------------------

    def build_plan_adjustments(self, signals, plan):
        """
        Convert feedback signals → planner-level improvements
        """
        try:
            plan = copy.deepcopy(self._safe_dict(plan))
            signals = self._safe_list(signals)

            metadata = self._safe_dict(plan.get("metadata"))
            features = self._safe_list(metadata.get("features"))

            enhancements = []
            fixes = []

            for s in signals:
                if not isinstance(s, dict):
                    continue

                content = str(s.get("content") or "").lower()

                if not content:
                    continue

                # ---- FIX DETECTION ----
                if any(k in content for k in [
                    "missing import",
                    "undefined",
                    "not found",
                    "syntax",
                    "error",
                    "exception"
                ]):
                    fixes.append(content)

                # ---- FEATURE ENHANCEMENT ----
                if any(k in content for k in [
                    "validation",
                    "logging",
                    "security",
                    "auth",
                    "cache",
                    "performance",
                    "test",
                    "config"
                ]):
                    enhancements.append(content)

            enhancements = self._deduplicate(enhancements)
            fixes = self._deduplicate(fixes)

            adjustments = {
                "enhancements": enhancements[:10],
                "fixes": fixes[:10]
            }

            return adjustments

        except Exception as e:
            log_error(f"[FEEDBACK_INTEGRATOR] Plan adjustment failed → {e}")
            return {"enhancements": [], "fixes": []}

    # ---------------------------
    # PLAN MERGING
    # ---------------------------

    def apply_adjustments(self, plan, adjustments):
        """
        Merge adjustments into planner plan safely
        """
        try:
            plan = copy.deepcopy(self._safe_dict(plan))
            adjustments = self._safe_dict(adjustments)

            metadata = self._safe_dict(plan.get("metadata"))
            features = self._safe_list(metadata.get("features"))

            # Add enhancements as features
            for e in adjustments.get("enhancements", []):
                if isinstance(e, str) and e not in features:
                    features.append(e)

            metadata["features"] = self._deduplicate(features)
            plan["metadata"] = metadata

            # Inject fix hints into plan
            if adjustments.get("fixes"):
                plan["retry_hint"] = "\n".join(
                    f"- Fix: {f}" for f in adjustments["fixes"][:5]
                )

            log_info("[FEEDBACK_INTEGRATOR] Plan adjusted successfully")
            return plan

        except Exception as e:
            log_error(f"[FEEDBACK_INTEGRATOR] Apply failed → {e}")
            return plan

    # ---------------------------
    # HELPER
    # ---------------------------

    def _deduplicate(self, items):
        seen = set()
        result = []

        for item in items:
            key = str(item).lower().strip()
            if key and key not in seen:
                seen.add(key)
                result.append(item)

        return result[:20]

    # ---------------------------
    # FULL PIPELINE
    # ---------------------------

    def process(self, feedback, plan):
        """
        Full pipeline:
        feedback → signals → adjustments → updated plan
        """
        try:
            signals = self.extract_learning_signals(feedback)

            if not signals:
                return plan

            adjustments = self.build_plan_adjustments(signals, plan)

            updated_plan = self.apply_adjustments(plan, adjustments)

            return updated_plan

        except Exception as e:
            log_error(f"[FEEDBACK_INTEGRATOR] Process failed → {e}")
            return plan