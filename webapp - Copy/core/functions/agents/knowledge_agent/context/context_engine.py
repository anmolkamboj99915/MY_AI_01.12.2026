from core.functions.logging.logger import log_info


class ContextEngine:
    """
    Stage 30 — Context Engine (Advanced Context Builder)

    Purpose:
    - transform ranked chunks into structured, usable knowledge
    - adapt output based on:
        • intent
        • code signals
        • complexity
    - improve clarity + usability

    Rules:
    - NO retrieval
    - NO ranking
    - deterministic only
    """

    MAX_ITEMS = 6
    MAX_LENGTH = 4000

    def run(self, chunks, intent, analysis=None):
        if not isinstance(chunks, (list, tuple)):
            return ""

        if not isinstance(intent, str):
            intent = "build"
        else:
            intent = intent.strip().lower()

        if not isinstance(analysis, dict):
            analysis = {}

        is_code = bool(analysis.get("is_code_query", False))

        # ---------------------------
        # 1. CLEAN + LIMIT
        # ---------------------------
        selected = self._select_chunks(chunks)

        if not selected:
            return ""

        # ---------------------------
        # 2. BUILD CONTEXT
        # ---------------------------
        if intent == "debug":
            context = self._build_debug(selected)
        elif intent == "explain":
            context = self._build_explain(selected)
        elif intent == "optimize":
            context = self._build_optimize(selected)
        else:
            context = self._build_build(selected, is_code)

        # ---------------------------
        # 3. SAFE TRUNCATION
        # ---------------------------
        context = self._truncate(context)

        try:
            log_info(f"[CONTEXT_ENGINE] size={len(context)}")
        except Exception:
            pass

        return context

    # --------------------------------------------------
    # CHUNK SELECTION
    # --------------------------------------------------

    def _select_chunks(self, chunks):
        seen = set()
        selected = []

        for c in chunks:
            if not isinstance(c, str):
                c = str(c or "")

            text = c.strip()
            if not text:
                continue

            key = text.lower()

            if key in seen:
                continue

            seen.add(key)
            selected.append(text)

            if len(selected) >= self.MAX_ITEMS:
                break

        return selected

    # --------------------------------------------------
    # BUILDERS
    # --------------------------------------------------

    def _build_debug(self, chunks):
        parts = ["[DEBUG GUIDE]\n"]

        for i, c in enumerate(chunks, 1):
            parts.append(f"{i}. {c}\n")

        return "\n".join(parts)

    def _build_build(self, chunks, is_code):
        parts = ["[IMPLEMENTATION]\n"]

        for i, c in enumerate(chunks, 1):
            prefix = "Step" if not is_code else "Code Step"
            parts.append(f"{prefix} {i}: {c}\n")

        return "\n".join(parts)

    def _build_explain(self, chunks):
        parts = ["[EXPLANATION]\n"]

        for c in chunks:
            parts.append(f"{c}\n")

        return "\n".join(parts)

    def _build_optimize(self, chunks):
        parts = ["[OPTIMIZATION]\n"]

        for c in chunks:
            parts.append(f"- {c}\n")

        return "\n".join(parts)

    # --------------------------------------------------
    # TRUNCATION
    # --------------------------------------------------

    def _truncate(self, text):
        if not isinstance(text, str):
            text = str(text or "")

        if len(text) <= self.MAX_LENGTH:
            return text

        trimmed = text[:self.MAX_LENGTH]

        if "\n" in trimmed:
            return trimmed.rsplit("\n", 1)[0]

        return trimmed