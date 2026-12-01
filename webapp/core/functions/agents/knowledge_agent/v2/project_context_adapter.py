from core.functions.logging.logger import log_info


class ProjectContextAdapter:
    """
    Stage 26 — Project-Aware Deep Injection

    Purpose:
    - align knowledge with project stack
    - prioritize relevant patterns
    - filter irrelevant tech noise

    RULES:
    - NO retrieval
    - NO external calls
    - deterministic only
    """

    TECH_SIGNALS = {
        "django": ["model", "queryset", "orm", "views"],
        "flask": ["route", "request", "app"],
        "react": ["component", "hook", "state", "props"],
        "sql": ["query", "table", "join"],
        "api": ["endpoint", "request", "response"],
    }

    def run(self, chunks, project_context=""):
        if not isinstance(chunks, (list, tuple)):
            return []

        if not isinstance(project_context, str):
            project_context = str(project_context or "")

        ctx = project_context.lower()

        detected_techs = self._detect_techs(ctx)

        if not detected_techs:
            return list(chunks)

        scored = []

        for chunk in chunks:
            if not isinstance(chunk, str):
                chunk = str(chunk or "")

            text = chunk.strip()
            if not text:
                continue

            score = self._score(text, detected_techs)
            scored.append((score, text))

        ranked = sorted(scored, key=lambda x: (-x[0], x[1]))
        result = [r[1] for r in ranked]

        try:
            log_info(f"[PROJECT_ADAPTER] techs={detected_techs}")
        except Exception:
            pass

        return result

    # ----------------------------------------

    def _detect_techs(self, ctx):
        detected = set()

        for tech in self.TECH_SIGNALS.keys():
            if tech in ctx:
                detected.add(tech)

        return detected

    def _score(self, chunk, techs):
        c = chunk.lower()

        score = 0

        for tech in techs:
            signals = self.TECH_SIGNALS.get(tech, [])

            for s in signals:
                if s in c:
                    score += 2

        return score