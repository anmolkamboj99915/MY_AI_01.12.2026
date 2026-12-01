from core.functions.logging.logger import log_info


class CrossTechMapper:
    """
    Stage 19 — Cross-Tech Mapper

    Purpose:
    - enrich chunks with related technology mappings
    - help retrieval reasoning across ecosystems
    - provide alternative mental models

    Example:
        Django ORM ↔ SQLAlchemy
        REST API ↔ Express ↔ Django REST Framework

    Rules:
    - NO retrieval
    - NO ranking
    - NO mutation of original chunks
    - deterministic only
    """

    # ----------------------------------------
    # STATIC MAPPING (expandable later)
    # ----------------------------------------
    TECH_RELATIONS = {
        "django": ["sql", "api"],
        "flask": ["api"],
        "react": ["javascript"],
        "node": ["javascript"],
        "sql": ["django", "flask"],
        "api": ["django", "flask", "node"],
        "javascript": ["react", "node"],
    }

    def map(self, chunks, techs):
        if not isinstance(chunks, (list, tuple)):
            return []

        if not isinstance(techs, (list, tuple, set)):
            techs = []

        techs = set(techs)

        # ---------------------------
        # DETERMINE RELATED TECHS
        # ---------------------------
        related_techs = set()

        for tech in techs:
            mapped = self.TECH_RELATIONS.get(tech, [])
            for t in mapped:
                if t not in techs:
                    related_techs.add(t)

        if not related_techs:
            return list(chunks)

        enriched_chunks = []

        for chunk in chunks:
            if not isinstance(chunk, str):
                chunk = str(chunk or "")

            text = chunk.strip()
            if not text:
                continue

            enriched_chunks.append(text)

            # ---------------------------
            # ADD LIGHTWEIGHT CROSS HINT
            # ---------------------------
            hint = self._build_hint(text, related_techs)

            if hint:
                enriched_chunks.append(hint)

        try:
            log_info(f"[CROSS_TECH] related={list(related_techs)}")
        except Exception:
            pass

        return enriched_chunks

    # ----------------------------------------
    # HELPERS
    # ----------------------------------------

    def _build_hint(self, chunk, related_techs):
        """
        Adds minimal cross-tech awareness hint
        (kept lightweight to avoid noise)
        """

        lowered = chunk.lower()

        matches = []

        for tech in related_techs:
            if tech in lowered:
                matches.append(tech)

        if not matches:
            return ""

        # keep hint minimal (avoid bloating chunks)
        related_str = ", ".join(sorted(set(matches)))

        return f"[Related concepts: {related_str}]"