from core.functions.logging.logger import log_info


class OutputValidator:
    """
    Stage 27 (Final Layer) — Output Validator

    Purpose:
    - validate final context before returning to user
    - prevent low-quality / empty / noisy output
    - enforce minimal usefulness

    Rules:
    - NO generation
    - NO heavy processing
    - only filtering + light normalization
    """

    MIN_LENGTH = 30
    MAX_REPETITION_RATIO = 0.55

    INVALID_PATTERNS = [
        "lorem ipsum",
        "dummy",
        "placeholder",
        "todo",
        "fixme",
        "undefined",
        "n/a"
    ]

    def run(self, context):
        if not isinstance(context, str):
            context = str(context or "")

        text = context.strip()

        if not text:
            return ""

        is_valid = self._is_valid(text)

        if not is_valid:
            if self._looks_structured(text):
                try:
                    log_info("[OUTPUT_VALIDATOR] bypass (structured output)")
                except Exception:
                    pass
            else:
                return ""

        text = self._normalize(text)

        try:
            log_info(f"[OUTPUT_VALIDATOR] valid length={len(text)}")
        except Exception:
            pass

        return text

    # --------------------------------------------------
    # VALIDATION
    # --------------------------------------------------

    def _is_valid(self, text):
        t = text.lower()

        # ---------------------------
        # LENGTH CHECK
        # ---------------------------
        if len(t) < self.MIN_LENGTH and not self._looks_structured(text):
            return False

        # ---------------------------
        # INVALID PATTERNS
        # ---------------------------
        for pattern in self.INVALID_PATTERNS:
            if pattern in t:
                return False

        # ---------------------------
        # REPETITION CHECK
        # ---------------------------
        words = [w.strip(".,!?:;()[]{}\"'") for w in t.split() if w]

        if len(words) > 10:
            unique_ratio = len(set(words)) / len(words)

            if unique_ratio < self.MAX_REPETITION_RATIO:
                return False

        return True

    def _looks_structured(self, text):
        """
        Allow structured outputs like:
        - Step 1:
        - 1. ...
        - - bullet
        - [DEBUG GUIDE]
        """
        t = text.lower()

        indicators = [
            "step ",
            "1.",
            "2.",
            "- ",
            "[debug",
            "[implementation",
            "[explanation",
            "[optimization"
        ]

        return any(ind in t for ind in indicators)

    # --------------------------------------------------
    # NORMALIZATION
    # --------------------------------------------------

    def _normalize(self, text):
        """
        Light cleanup only
        """

        # remove excessive blank lines
        lines = [l.strip() for l in text.split("\n") if l.strip()]

        return "\n".join(lines)