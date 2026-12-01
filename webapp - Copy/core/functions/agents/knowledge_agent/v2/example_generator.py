from core.functions.logging.logger import log_info


class ExampleGenerator:
    """
    Stage 21 — Example Generator

    Purpose:
    - inject code examples into knowledge chunks
    - improve code generation quality
    - convert abstract knowledge → actionable patterns

    RULES:
    - NO external calls
    - NO LLM usage
    - NO heavy parsing
    - deterministic only
    """

    MAX_EXAMPLES = 3

    def run(self, query, chunks, intent=None):
        if not isinstance(chunks, (list, tuple)):
            return []

        if not isinstance(query, str):
            query = str(query or "")

        enriched = []
        example_count = 0

        wants_code = self._needs_code(query, intent)

        for chunk in chunks:
            if not isinstance(chunk, str):
                chunk = str(chunk or "")

            text = chunk.strip()
            if not text:
                continue

            enriched.append(text)

            # ---------------------------
            # ADD EXAMPLES ONLY IF NEEDED
            # ---------------------------
            if wants_code and example_count < self.MAX_EXAMPLES:
                example = self._extract_or_generate_example(text)

                if example:
                    enriched.append(example)
                    example_count += 1

        try:
            log_info(f"[EXAMPLE_GENERATOR] examples={example_count}")
        except Exception:
            pass

        return enriched

    # ----------------------------------------
    # HELPERS
    # ----------------------------------------

    def _needs_code(self, query, intent):
        q = query.lower()

        if intent == "build":
            return True

        keywords = [
            "code", "function", "class", "api",
            "implement", "create", "build", "example"
        ]

        return any(k in q for k in keywords)

    def _extract_or_generate_example(self, chunk):
        lower = chunk.lower()

        # ---------------------------
        # CASE 1: already has code
        # ---------------------------
        if "def " in chunk or "class " in chunk:
            return f"[Example]\n{chunk}"

        # ---------------------------
        # CASE 2: simple API pattern
        # ---------------------------
        if "api" in lower or "endpoint" in lower:
            return """[Example]
def example_api():
    return {"status": "success"}
"""

        # ---------------------------
        # CASE 3: database pattern
        # ---------------------------
        if "model" in lower or "database" in lower:
            return """[Example]
class ExampleModel:
    def __init__(self, name):
        self.name = name
"""

        # ---------------------------
        # CASE 4: generic function
        # ---------------------------
        if "function" in lower or "logic" in lower:
            return """[Example]
def example_function():
    pass
"""

        return ""