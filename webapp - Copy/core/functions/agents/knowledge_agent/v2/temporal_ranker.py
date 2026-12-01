from core.functions.logging.logger import log_info


class TemporalRanker:
    """
    Stage 24 — Temporal Awareness

    Purpose:
    - prioritize modern practices
    - de-prioritize deprecated patterns

    RULES:
    - NO external calls
    - NO real-time data
    - keyword-based only
    """

    MODERN_SIGNALS = [
        "latest", "modern", "recommended", "best practice",
        "async", "fastapi", "react", "hooks", "v2", "v3"
    ]

    DEPRECATED_SIGNALS = [
        "deprecated", "legacy", "old", "outdated",
        "django 1", "python 2", "callback hell"
    ]

    def run(self, chunks):
        if not isinstance(chunks, (list, tuple)):
            return []

        scored = []

        for chunk in chunks:
            if not isinstance(chunk, str):
                chunk = str(chunk or "")

            text = chunk.strip()
            if not text:
                continue

            score = self._score(text)
            scored.append((score, text))

        ranked = sorted(scored, key=lambda x: (-x[0], x[1]))
        result = [r[1] for r in ranked]

        try:
            log_info(f"[TEMPORAL] ranked={len(result)}")
        except Exception:
            pass

        return result

    # ----------------------------------------

    def _score(self, text):
        t = text.lower()

        score = 0

        for m in self.MODERN_SIGNALS:
            if m in t:
                score += 2

        for d in self.DEPRECATED_SIGNALS:
            if d in t:
                score -= 3

        return score