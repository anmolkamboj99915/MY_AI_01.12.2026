from core.functions.logging.logger import log_info, log_error


class SelfModifier:
    """
    Stage-5 Self Modifier (Controlled Evolution)

    Purpose:
    - Adjust generation behavior dynamically
    - Modify:
        - prompt rules
        - strategy hints
        - generation constraints

    IMPORTANT:
    - DOES NOT edit source files directly
    - ONLY modifies generation intelligence layer
    """

    def __init__(self):
        self._rules = []
        self._history = []

    # ---------------------------
    # SAFETY HELPERS
    # ---------------------------

    def _safe_str(self, value):
        try:
            return str(value).strip()
        except Exception:
            return ""

    def _safe_list(self, data):
        if isinstance(data, (list, tuple, set)):
            return list(data)
        return []

    def _deduplicate(self, items):
        seen = set()
        result = []
        for item in items:
            key = str(item).lower().strip()
            if key and key not in seen:
                seen.add(key)
                result.append(item)
        return result

    # ---------------------------
    # LEARN FROM FAILURES
    # ---------------------------

    def learn_from_feedback(self, feedback):
        """
        Convert feedback into rules
        """
        try:
            feedback = feedback if isinstance(feedback, dict) else {}

            issues = self._safe_list(feedback.get("issues", []))
            improvements = self._safe_list(feedback.get("improvements", []))

            new_rules = []

            for issue in issues:
                text = self._safe_str(issue).lower()

                if "import" in text:
                    new_rules.append("always include required imports")

                if "undefined" in text:
                    new_rules.append("avoid undefined variables")

                if "syntax" in text:
                    new_rules.append("ensure valid syntax")

                if "error" in text:
                    new_rules.append("handle errors properly")

                if "type" in text:
                    new_rules.append("ensure correct data types")

            for imp in improvements:
                text = self._safe_str(imp).lower()

                if "performance" in text:
                    new_rules.append("optimize performance where possible")

                if "readability" in text:
                    new_rules.append("improve code readability")

                if "structure" in text:
                    new_rules.append("follow clean architecture")

            new_rules = self._deduplicate(new_rules)

            if not new_rules:
                return []

            self._rules.extend(new_rules)
            self._rules = self._deduplicate(self._rules)[-50:]

            self._history.append({
                "type": "feedback_learning",
                "rules": new_rules
            })

            log_info(f"[SELF_MODIFIER] Learned {len(new_rules)} rules")

            return new_rules

        except Exception as e:
            log_error(f"[SELF_MODIFIER] Learning failed → {e}")
            return []

    # ---------------------------
    # LEARN FROM HIGH QUALITY CODE
    # ---------------------------

    def learn_from_success(self, code, score):
        """
        Extract positive patterns
        """
        try:
            code = self._safe_str(code)

            if not code or score < 70:
                return []

            rules = []

            if "try:" in code:
                rules.append("use try/except for stability")

            if "class " in code:
                rules.append("use class-based structure where applicable")

            if "def " in code:
                rules.append("break logic into functions")

            if "if __name__" in code:
                rules.append("include execution entry point when needed")

            rules = self._deduplicate(rules)

            if not rules:
                return []

            self._rules.extend(rules)
            self._rules = self._deduplicate(self._rules)[-50:]

            self._history.append({
                "type": "success_learning",
                "rules": rules,
                "score": score
            })

            log_info(f"[SELF_MODIFIER] Learned from success → {len(rules)} rules")

            return rules

        except Exception as e:
            log_error(f"[SELF_MODIFIER] Success learning failed → {e}")
            return []

    # ---------------------------
    # BUILD MODIFIER BLOCK
    # ---------------------------

    def build_block(self):
        """
        Build injection block for prompt
        """
        try:
            if not self._rules:
                return ""

            lines = [
                f"- {r}" for r in self._rules[:10]
                if isinstance(r, str) and r.strip()
            ]

            if not lines:
                return ""

            return f"""
SELF-IMPROVEMENT RULES (AUTO-LEARNED):
{chr(10).join(lines)}
""".strip()

        except Exception as e:
            log_error(f"[SELF_MODIFIER] Block build failed → {e}")
            return ""

    # ---------------------------
    # APPLY MODIFICATION
    # ---------------------------

    def enhance_prompt(self, prompt):
        """
        Inject self-learned rules into prompt
        """
        try:
            prompt = self._safe_str(prompt)

            if not prompt:
                return prompt

            block = self.build_block()

            if not block:
                return prompt

            if "OUTPUT RULES" in prompt:
                parts = prompt.split("OUTPUT RULES", 1)
                if len(parts) == 2:
                    enhanced = parts[0] + "\n\n" + block + "\n\nOUTPUT RULES" + parts[1]
                else:
                    enhanced = prompt + "\n\n" + block
            else:
                enhanced = prompt + "\n\n" + block

            return enhanced

        except Exception as e:
            log_error(f"[SELF_MODIFIER] Enhance failed → {e}")
            return prompt

    # ---------------------------
    # CONTROLLED EVOLUTION ENTRY
    # ---------------------------

    def process(self, code=None, score_data=None, feedback=None, prompt=None):
        """
        Full pipeline:
        - learn from feedback
        - learn from success
        - enhance prompt
        """
        try:
            score_data = score_data if isinstance(score_data, dict) else {}
            try:
                score = float(score_data.get("score", 0))
                if score != score:  # NaN check
                    score = 0
            except Exception:
                score = 0

            if isinstance(feedback, dict):
                self.learn_from_feedback(feedback)

            clean_code = self._safe_str(code)

            if clean_code and score >= 70:
                self.learn_from_success(clean_code, score)

            clean_prompt = self._safe_str(prompt)

            if clean_prompt:
                return self.enhance_prompt(clean_prompt)

            return clean_prompt

        except Exception as e:
            log_error(f"[SELF_MODIFIER] Process failed → {e}")
            return self._safe_str(prompt)
        