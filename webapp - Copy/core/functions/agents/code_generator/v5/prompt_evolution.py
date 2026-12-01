from core.functions.logging.logger import log_info, log_error


class PromptEvolution:
    """
    Stage-5 Prompt Evolution Engine

    Purpose:
    - Learn which prompts produce better code
    - Adapt prompt structure dynamically
    - Inject improvements safely (no instability)

    This DOES NOT replace prompt_builder.
    It enhances it with adaptive intelligence.
    """

    def __init__(self):
        self._history = []
        self._best_patterns = []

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
    # RECORD PROMPT PERFORMANCE
    # ---------------------------

    def record(self, prompt, score=None, feedback=None):
        """
        Store prompt performance
        """
        try:
            entry = {
                "prompt": self._safe_str(prompt)[:2000],
                "score": float(score) if isinstance(score, (int, float)) else 0.0,
                "feedback": feedback if isinstance(feedback, dict) else {}
            }

            self._history.append(entry)

            # keep memory bounded
            self._history = self._history[-50:]

            log_info(f"[PROMPT_EVOLUTION] Recorded prompt (score={entry['score']})")

        except Exception as e:
            log_error(f"[PROMPT_EVOLUTION] Record failed → {e}")

    # ---------------------------
    # ANALYZE BEST PROMPTS
    # ---------------------------

    def analyze(self):
        """
        Extract best performing prompt patterns
        """
        try:
            if not self._history:
                return []

            # sort by score
            sorted_items = sorted(
                self._history,
                key=lambda x: x.get("score", 0),
                reverse=True
            )

            top = sorted_items[:10]

            patterns = []

            for item in top:
                prompt = self._safe_str(item.get("prompt", "")).lower()

                if "import" in prompt:
                    patterns.append("ensure imports included")

                if "complete" in prompt or "fully working" in prompt:
                    patterns.append("force complete implementation")

                if "no explanation" in prompt:
                    patterns.append("strict no explanation rule")

                if "error" in prompt:
                    patterns.append("explicit error handling")

            patterns = self._deduplicate(patterns)

            self._best_patterns = patterns

            log_info(f"[PROMPT_EVOLUTION] Patterns extracted → {len(patterns)}")

            return patterns

        except Exception as e:
            log_error(f"[PROMPT_EVOLUTION] Analyze failed → {e}")
            return []

    # ---------------------------
    # BUILD IMPROVEMENT BLOCK
    # ---------------------------

    def build_block(self):
        """
        Build prompt improvement block
        """
        try:
            if not self._best_patterns:
                return ""

            lines = [f"- {p}" for p in self._best_patterns[:10]]

            if not lines:
                return ""

            return f"""
PROMPT OPTIMIZATION RULES (LEARNED):
{chr(10).join(lines)}
""".strip()

        except Exception as e:
            log_error(f"[PROMPT_EVOLUTION] Block build failed → {e}")
            return ""

    # ---------------------------
    # APPLY EVOLUTION
    # ---------------------------

    def enhance_prompt(self, base_prompt):
        """
        Inject learned improvements into prompt
        """
        try:
            base_prompt = self._safe_str(base_prompt)

            if not base_prompt:
                return base_prompt

            block = self.build_block()

            if not block:
                return base_prompt

            # inject before OUTPUT RULES if exists
            if "OUTPUT RULES" in base_prompt:
                parts = base_prompt.split("OUTPUT RULES", 1)
                if len(parts) == 2:
                    enhanced = parts[0] + "\n\n" + block + "\n\nOUTPUT RULES" + parts[1]
                else:
                    enhanced = base_prompt + "\n\n" + block
            else:
                enhanced = base_prompt + "\n\n" + block

            return enhanced

        except Exception as e:
            log_error(f"[PROMPT_EVOLUTION] Enhance failed → {e}")
            return base_prompt

    # ---------------------------
    # FEEDBACK-DRIVEN ADJUSTMENT
    # ---------------------------

    def adjust_from_feedback(self, feedback):
        """
        Adapt prompt rules based on failures
        """
        try:
            feedback = feedback if isinstance(feedback, dict) else {}

            issues = self._safe_list(feedback.get("issues", []))

            rules = []

            for issue in issues:
                text = self._safe_str(issue).lower()

                if "import" in text:
                    rules.append("always include required imports")

                if "undefined" in text:
                    rules.append("avoid undefined variables")

                if "syntax" in text:
                    rules.append("ensure valid syntax")

                if "error" in text:
                    rules.append("handle errors properly")

            rules = self._deduplicate(rules)

            if not rules:
                return ""

            return "\n".join(f"- {r}" for r in rules[:5])

        except Exception as e:
            log_error(f"[PROMPT_EVOLUTION] Feedback adjust failed → {e}")
            return ""

    # ---------------------------
    # FULL PIPELINE
    # ---------------------------

    def process(self, prompt, score=None, feedback=None):
        """
        Full evolution cycle:
        record → analyze → enhance
        """
        try:
            self.record(prompt, score, feedback)
            self.analyze()

            enhanced = self.enhance_prompt(prompt)

            # 🔥 integrate feedback-driven rules
            feedback_rules = self.adjust_from_feedback(feedback)
            if feedback_rules:
                enhanced = enhanced + "\n\nFEEDBACK ADJUSTMENTS:\n" + feedback_rules

            return enhanced

        except Exception as e:
            log_error(f"[PROMPT_EVOLUTION] Process failed → {e}")
            return prompt
        