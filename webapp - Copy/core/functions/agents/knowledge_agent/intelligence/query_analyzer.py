from core.functions.logging.logger import log_info


class QueryAnalyzer:
    """
    Stage 30 — Query Intelligence Analyzer

    Purpose:
    - extract signals from raw user prompt
    - normalize query for downstream systems
    - detect complexity + structure
    - provide base intelligence layer BEFORE classification

    Output:
    {
        "clean_query": str,
        "tokens": list[str],
        "is_code_query": bool,
        "complexity": "low | medium | high",
        "signals": {
            "length": int,
            "has_error_terms": bool,
            "has_question": bool,
            "has_code_keywords": bool,
        }
    }

    Rules:
    - NO external calls
    - NO retrieval
    - deterministic only
    """

    ERROR_KEYWORDS = [
        "error", "exception", "traceback", "fail", "bug"
    ]

    CODE_KEYWORDS = [
        "def", "class", "function", "api", "endpoint",
        "import", "return", "=>" 
    ]

    def run(self, query):
        if not isinstance(query, str):
            query = str(query or "")

        original = query
        clean = self._clean_text(query)

        tokens = clean.split()

        # ---------------------------
        # SIGNAL EXTRACTION
        # ---------------------------
        has_error_terms = any(word in tokens for word in self.ERROR_KEYWORDS)
        has_question = "?" in original or clean.startswith(("how", "what", "why"))
        has_code_keywords = any(word in tokens for word in self.CODE_KEYWORDS)

        is_code_query = has_code_keywords or self._detect_code_pattern(original)

        complexity = self._estimate_complexity(tokens, is_code_query)

        result = {
            "clean_query": clean,
            "tokens": tokens,
            "is_code_query": is_code_query,
            "complexity": complexity,
            "signals": {
                "length": len(tokens),
                "has_error_terms": has_error_terms,
                "has_question": has_question,
                "has_code_keywords": has_code_keywords,
            }
        }

        try:
            log_info(f"[QUERY_ANALYZER] complexity={complexity} code={is_code_query}")
        except Exception:
            pass

        return result

    # --------------------------------------------------
    # HELPERS
    # --------------------------------------------------

    def _clean_text(self, text):
        text = text.lower()

        for ch in [",", ".", "!", "?", ":", ";", "(", ")", "[", "]"]:
            text = text.replace(ch, " ")

        text = " ".join(text.split())
        return text.strip()

    def _detect_code_pattern(self, text):
        """
        Detect raw code-like patterns
        """
        t = text

        return (
            ("{" in t and "}" in t) or
            ("(" in t and ")" in t and ";" in t) or
            ("\n" in t and ("def " in t or "class " in t))
        )

    def _estimate_complexity(self, tokens, is_code):
        length = len(tokens)

        if is_code or length > 25:
            return "high"

        if length > 10:
            return "medium"

        return "low"