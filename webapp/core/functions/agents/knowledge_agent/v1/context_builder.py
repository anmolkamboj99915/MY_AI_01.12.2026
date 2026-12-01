from core.functions.logging.logger import log_info


class ContextBuilder:
    """
    Stage 11 — Context Builder

    Purpose:
    - convert ranked chunks → structured knowledge
    - shape output based on intent
    - keep response concise + usable

    Rules:
    - NO retrieval here
    - NO ranking here
    - deterministic formatting only
    """

    MAX_CHUNKS = 5
    MAX_LENGTH = 4000

    def run(self, query, chunks, intent):
        if not isinstance(query, str):
            query = str(query or "")

        if not isinstance(chunks, (list, tuple)):
            return ""

        # ---------------------------
        # 1. LIMIT CHUNKS
        # ---------------------------
        seen = set()
        selected_chunks = []

        for c in chunks:
            if not isinstance(c, str):
                c = str(c or "")

            cleaned = c.strip()
            if not cleaned:
                continue

            normalized = cleaned.lower()

            if normalized in seen:
                continue

            seen.add(normalized)
            selected_chunks.append(cleaned)

            if len(selected_chunks) >= self.MAX_CHUNKS:
                break

        if not selected_chunks:
            return ""

        # ---------------------------
        # 2. BUILD INTENT-AWARE OUTPUT
        # ---------------------------
        if intent == "debug":
            context = self._build_debug_context(selected_chunks)
        elif intent == "explain":
            context = self._build_explain_context(selected_chunks)
        elif intent == "optimize":
            context = self._build_optimize_context(selected_chunks)
        else:  # build (default)
            context = self._build_build_context(selected_chunks)

        # ---------------------------
        # 3. TRUNCATE FINAL OUTPUT
        # ---------------------------
        if len(context) > self.MAX_LENGTH:
            truncated = context[:self.MAX_LENGTH]

            # cut safely at last full line
            if "\n" in truncated:
                context = truncated.rsplit("\n", 1)[0]
            else:
                context = truncated

        try:
            log_info(f"[CONTEXT_BUILDER] size={len(context)}")
        except Exception:
            pass

        return context

    # ---------------------------
    # INTENT BUILDERS
    # ---------------------------

    def _build_debug_context(self, chunks):
        parts = ["[DEBUG SOLUTIONS]\n"]
        for i, chunk in enumerate(chunks, 1):
            parts.append(f"{i}. {chunk}\n")
        return "\n".join(parts)

    def _build_build_context(self, chunks):
        parts = ["[IMPLEMENTATION GUIDE]\n"]
        for i, chunk in enumerate(chunks, 1):
            parts.append(f"Step {i}: {chunk}\n")
        return "\n".join(parts)

    def _build_explain_context(self, chunks):
        parts = ["[EXPLANATION]\n"]
        for chunk in chunks:
            parts.append(f"{chunk}\n")
        return "\n".join(parts)

    def _build_optimize_context(self, chunks):
        parts = ["[OPTIMIZATION TIPS]\n"]
        for i, chunk in enumerate(chunks, 1):
            parts.append(f"- {chunk}\n")
        return "\n".join(parts)