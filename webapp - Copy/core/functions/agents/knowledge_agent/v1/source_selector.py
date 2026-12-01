from core.functions.logging.logger import log_info


class SourceSelector:
    """
    Stage 15 (foundation) — Dynamic Source Selection

    Purpose:
    - decide WHICH sources to use before retrieval
    - keep retrieval layer clean
    - allow future expansion (github, memory, etc.)

    Rules:
    - NO retrieval here
    - NO external calls
    - deterministic selection only
    """

    BASE_SOURCES = ["internal"]  # always included

    TECH_SOURCE_MAP = {
        "python": ["docs"],
        "django": ["docs"],
        "flask": ["docs"],
        "javascript": ["docs"],
        "react": ["docs"],
        "html": ["docs"],
        "css": ["docs"],
        "sql": ["docs"],
        "api": ["docs"],
    }

    INTENT_SOURCE_MAP = {
        "debug": ["stackoverflow"],
        "build": ["docs"],
        "optimize": ["stackoverflow"],
        "explain": ["docs"],
    }

    def run(self, techs, intent):
        sources = set(self.BASE_SOURCES)

        # ---------------------------
        # 1. TECH-BASED SOURCES
        # ---------------------------
        if isinstance(techs, (list, tuple, set)):
            for tech in techs:
                if not tech:
                    continue

                key = str(tech).strip().lower()
                mapped = self.TECH_SOURCE_MAP.get(key)

                if mapped:
                    sources.update(mapped)

        # ---------------------------
        # 2. INTENT-BASED SOURCES
        # ---------------------------
        if intent:
            key = str(intent).strip().lower()
            mapped = self.INTENT_SOURCE_MAP.get(key)

            if mapped:
                sources.update(mapped)

        # ---------------------------
        # 3. GUARANTEE INTERNAL SOURCE (CRITICAL FOR RETRIEVER)
        # ---------------------------
        sources.add("internal")

        result = sorted(sources)

        try:
            log_info(f"[SOURCE_SELECTOR] → {result}")
        except Exception:
            pass

        return result