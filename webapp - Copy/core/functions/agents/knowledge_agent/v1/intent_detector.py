import re
from core.functions.logging.logger import log_info


class IntentDetector:
    """
    Stage 7 — Intent Detection Layer

    Detects user intent from prompt.

    Current:
    - rule-based (fast, deterministic)

    Future:
    - replace with ML classifier without breaking interface
    """

    INTENT_PATTERNS = {
        "debug": [
            r"\berror\b",
            r"\bbug\b",
            r"\bexception\b",
            r"\btraceback\b",
            r"\bnot working\b",
            r"\bfails?\b",
            r"\bfix\b",
        ],
        "build": [
            r"\bcreate\b",
            r"\bbuild\b",
            r"\bmake\b",
            r"\bgenerate\b",
            r"\bimplement\b",
        ],
        "optimize": [
            r"\boptimi[sz]e\b",
            r"\bimprove\b",
            r"\bperformance\b",
            r"\bfaster\b",
        ],
        "explain": [
            r"\bwhat\s+is\b",
            r"\bwhat'?s\b",
            r"\bhow\s+does\b",
            r"\bhow\s+to\b",
            r"\bexplain\b",
            r"\bunderstand\b",
        ],
    }

    DEFAULT_INTENT = "build"

    def run(self, prompt):
        if not isinstance(prompt, str):
            prompt = str(prompt or "")

        text = prompt.lower()
        scores = {}

        # Score intents based on matches
        for intent, patterns in self.INTENT_PATTERNS.items():
            count = 0
            for pattern in patterns:
                try:
                    if re.search(pattern, text):
                        count += 1
                except Exception:
                    continue
            if count > 0:
                scores[intent] = count

        # Select best intent
        if scores:
            # priority order for tie-breaking
            PRIORITY = ["debug", "optimize", "build", "explain"]

            selected_intent = sorted(
                scores.items(),
                key=lambda x: (x[1], -PRIORITY.index(x[0]) if x[0] in PRIORITY else 0),
                reverse=True
            )[0][0]
        else:
            selected_intent = self.DEFAULT_INTENT

        try:
            log_info(f"[INTENT_DETECTOR] → {selected_intent}")
        except Exception:
            pass

        return selected_intent