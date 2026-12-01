from core.functions.logging.logger import log_info, log_error


class MistakePredictor:

    def __init__(self):
        self.common_risks = [
            "missing authentication",
            "no database design",
            "no error handling",
            "no validation",
            "no testing",
            "no scalability planning"
        ]

    # ---------------------------
    # INTERNAL HELPERS
    # ---------------------------

    def _normalize(self, items):
        return [
            str(i).lower().strip()
            for i in items
            if isinstance(i, (str, int, float)) and str(i).strip()
        ]

    def _contains(self, features, keyword):
        return any(isinstance(f, str) and keyword in f for f in features)

    def _deduplicate(self, items):
        seen = set()
        result = []

        for item in items:
            if item not in seen:
                seen.add(item)
                result.append(item)

        return result

    # ---------------------------
    # MAIN PREDICTION
    # ---------------------------

    def predict(self, context):
        """
        context → dict (project / goal / plan)
        returns → list of predicted risks
        """

        try:
            risks = []

            if not isinstance(context, dict):
                log_error("[MISTAKE_PREDICTOR] Invalid context")
                return risks

            features = self._normalize(context.get("features", []))

            # ---------------- BASIC CHECKS ----------------

            if not self._contains(features, "authentication"):
                risks.append("missing authentication")

            if not self._contains(features, "database"):
                risks.append("no database design")

            if not self._contains(features, "api") and not self._contains(features, "backend"):
                risks.append("no backend/api layer")

            if not self._contains(features, "testing"):
                risks.append("no testing")

            if not self._contains(features, "validation"):
                risks.append("no validation")

            # ---------------- PLAN STRUCTURE CHECK ----------------

            plan = context.get("plan")

            if isinstance(plan, dict):

                files = plan.get("files", [])
                folders = plan.get("folders", [])

                if not files and not folders:
                    risks.append("empty architecture plan")

                # check both string and dict paths
                paths = []

                if isinstance(files, list):
                    for f in files:
                        if isinstance(f, dict):
                            paths.append(str(f.get("path", "")).lower())
                        elif isinstance(f, str):
                            paths.append(f.lower())

                if any("error" in p for p in paths):
                    risks.append("potential faulty plan content")

            # ---------------- GOAL CHECK ----------------

            if context.get("type") == "goal" and not context.get("tasks"):
                risks.append("goal has no tasks defined")

            risks = self._deduplicate(risks)

            log_info(f"[MISTAKE_PREDICTOR] Risks detected → {len(risks)}")

            return risks

        except Exception as e:
            log_error(f"[MISTAKE_PREDICTOR] Prediction failed → {e}")
            return []

    # ---------------------------
    # RISK SCORING
    # ---------------------------

    def score_risk(self, risks):
        """
        returns severity score (0–1)
        """

        try:
            if not isinstance(risks, list):
                return 0.0

            risks = self._deduplicate(risks)

            if not risks:
                return 0.0

            base = min(len(risks) * 0.2, 1.0)
            return round(base, 2)

        except Exception as e:
            log_error(f"[MISTAKE_PREDICTOR] Scoring failed → {e}")
            return 0.0

    # ---------------------------
    # APPLY PREVENTION
    # ---------------------------

    def inject_prevention(self, prompt, risks):
        """
        Modify prompt to reduce predicted failures
        """

        try:
            if not isinstance(prompt, str) or not isinstance(risks, list) or not risks:
                return prompt

            risks = self._deduplicate(risks)

            prevention_text = "\n".join(f"- Avoid: {r}" for r in risks)

            improved_prompt = f"""
{prompt}

# Risk Prevention:
{prevention_text}
"""

            return improved_prompt.strip()

        except Exception as e:
            log_error(f"[MISTAKE_PREDICTOR] Injection failed → {e}")
            return prompt