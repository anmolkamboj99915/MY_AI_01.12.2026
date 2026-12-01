from core.functions.logging.logger import log_info


class QueryRewriter:
    """
    Stage 8 — Query Rewriter

    Purpose:
    - normalize user prompt
    - inject tech + intent signals
    - improve retrieval quality

    Rules:
    - NO external calls
    - NO retrieval here
    - deterministic transformation only
    """

    def run(self, user_prompt, techs, intent, project_context=""):
        if not isinstance(user_prompt, str):
            user_prompt = str(user_prompt or "")

        if not isinstance(project_context, str):
            project_context = str(project_context or "")

        base_query = self._clean_text(user_prompt)

        # ---------------------------
        # 1. TECH INJECTION
        # ---------------------------
        tech_part = ""
        if techs:
            cleaned_techs = []

            for t in techs:
                if not t:
                    continue
                cleaned_techs.append(str(t).strip().lower())

            if cleaned_techs:
                tech_part = " ".join(sorted(set(cleaned_techs)))

        # ---------------------------
        # 2. INTENT PREFIXING
        # ---------------------------
        intent = str(intent or "").strip().lower()
        intent_prefix = self._get_intent_prefix(intent)

        # ---------------------------
        # 3. PROJECT CONTEXT (optional)
        # ---------------------------
        context_part = ""
        if project_context.strip():
            context_part = f"context: {project_context.strip()}"

        # ---------------------------
        # 4. FINAL QUERY BUILD
        # ---------------------------
        parts = [
            intent_prefix,
            tech_part,
            base_query,
            context_part
        ]

        refined_query = " | ".join([p for p in parts if p])

        try:
            log_info(f"[QUERY_REWRITER] → {refined_query}")
        except Exception:
            pass

        return refined_query

    # ---------------------------
    # INTERNAL HELPERS
    # ---------------------------
    def _get_intent_prefix(self, intent):
        mapping = {
            "debug": "fix error",
            "build": "implementation guide",
            "optimize": "performance optimization",
            "explain": "concept explanation",
        }
        return mapping.get(intent, "implementation guide")
    
    def _clean_text(self, text):
        if not isinstance(text, str):
            text = str(text or "")

        text = text.lower()

        # remove basic punctuation
        for ch in [",", ".", "!", "?", ":", ";", "(", ")", "[", "]"]:
            text = text.replace(ch, " ")

        # normalize spaces
        text = " ".join(text.split())

        return text.strip()