from core.functions.logging.logger import log_info


class CodeSignalDetector:
    """
    Stage 20 — Code-Aware Signal Detector

    Purpose:
    - detect whether user query OR retrieved chunks are code-heavy
    - guide downstream systems (ranking / context builder / examples)

    Signals detected:
    - function definitions (def, function, =>)
    - class definitions
    - import statements
    - code-like syntax patterns

    Output:
    {
        "has_code": bool,
        "code_ratio": float,
        "signals": {
            "functions": int,
            "classes": int,
            "imports": int,
            "snippets": int
        }
    }

    Rules:
    - NO external calls
    - NO mutation of input
    - deterministic
    """

    def run(self, query, chunks):
        if not isinstance(query, str):
            query = str(query or "")

        if not isinstance(chunks, (list, tuple)):
            chunks = []

        text_blocks = [query] + list(chunks)

        signals = {
            "functions": 0,
            "classes": 0,
            "imports": 0,
            "snippets": 0,
        }

        total_blocks = 0
        code_blocks = 0

        for block in text_blocks:
            if not isinstance(block, str):
                block = str(block or "")

            cleaned = block.strip()
            if not cleaned:
                continue

            total_blocks += 1

            is_code = False

            # ---------------------------
            # FUNCTION DETECTION
            # ---------------------------
            if "def " in cleaned or "=>" in cleaned or "function " in cleaned:
                signals["functions"] += 1
                is_code = True

            # ---------------------------
            # CLASS DETECTION
            # ---------------------------
            if "class " in cleaned:
                signals["classes"] += 1
                is_code = True

            # ---------------------------
            # IMPORT DETECTION
            # ---------------------------
            if "import " in cleaned or "from " in cleaned:
                signals["imports"] += 1
                is_code = True

            # ---------------------------
            # GENERIC CODE SNIPPET SIGNAL
            # ---------------------------
            if (
                "{" in cleaned and "}" in cleaned
            ) or (
                "(" in cleaned and ")" in cleaned and ";" in cleaned
            ):
                signals["snippets"] += 1
                is_code = True

            if is_code:
                code_blocks += 1

        code_ratio = 0.0
        if total_blocks > 0:
            code_ratio = round(code_blocks / total_blocks, 3)

        result = {
            "has_code": code_blocks > 0,
            "code_ratio": code_ratio,
            "signals": signals,
        }

        try:
            log_info(f"[CODE_SIGNAL] → {result}")
        except Exception:
            pass

        return result