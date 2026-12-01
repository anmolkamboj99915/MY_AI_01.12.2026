from core.functions.logging.logger import log_info


class PersonalizationEngine:
    """
    Stage 25 — Personalization Layer

    Purpose:
    - adapt knowledge to project context
    - prioritize relevant domain patterns

    RULES:
    - NO user tracking DB
    - NO external storage
    - lightweight heuristics only
    """

    def run(self, chunks, project_context="", intent=None):
        if not isinstance(chunks, (list, tuple)):
            return []

        if not isinstance(project_context, str):
            project_context = str(project_context or "")

        ctx = project_context.lower()

        scored = []

        for chunk in chunks:
            if not isinstance(chunk, str):
                chunk = str(chunk or "")

            text = chunk.strip()
            if not text:
                continue

            score = self._score(text, ctx, intent)
            scored.append((score, text))

        ranked = sorted(scored, key=lambda x: (-x[0], x[1]))
        result = [r[1] for r in ranked]

        try:
            log_info(f"[PERSONALIZATION] ranked={len(result)}")
        except Exception:
            pass

        return result

    # ----------------------------------------

    def _score(self, chunk, ctx, intent):
        c = chunk.lower()

        score = 0

        # context matching
        for word in ctx.split():
            if word in c:
                score += 1

        # intent bias
        if intent == "debug" and "error" in c:
            score += 2

        if intent == "build" and ("step" in c or "implement" in c):
            score += 2

        if intent == "optimize" and "performance" in c:
            score += 2

        return score