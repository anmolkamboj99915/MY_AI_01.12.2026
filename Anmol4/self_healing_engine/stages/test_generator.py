from core.logger import log_error
import re
import ast


class TestGenerator:
    """
    PURPOSE:
    - Generate minimal test cases using AI
    - Help validate edge cases (optional layer)
    """

    def __init__(self, ai_router):
        self.ai = ai_router

    def generate(self, code: str) -> str:
        if not code or not code.strip():
            return ""

        try:
            prompt = self._build_prompt(code)

            response = self.ai.generate(prompt)

            if not response or not isinstance(response, str):
                return ""

            # ✅ extract code from markdown if present
            match = re.search(r"```(?:python)?\n([\s\S]*?)```", response)
            if match:
                cleaned = match.group(1).strip()
            else:
                cleaned = response.strip()

            # ✅ validate generated code
            try:
                ast.parse(cleaned)
            except Exception:
                return ""

            return cleaned

        except Exception as e:
            log_error(f"[TEST_GEN] Failed: {e}")
            return ""

    # ------------------ INTERNAL ------------------ #

    def _build_prompt(self, code: str) -> str:
        # ✅ safer truncation (avoid breaking syntax)
        safe_code = code[:1000]
        if not safe_code.endswith("\n"):
            safe_code = safe_code.rsplit("\n", 1)[0]

        return f"""
You are a Python test generator.

RULES:
- Generate simple test cases (no pytest, no unittest)
- Use only basic Python (assert, print)
- Do NOT import any external libraries
- Do NOT modify original code
- Keep tests minimal and relevant

OUTPUT:
- ONLY valid Python code
- NO explanations
- NO markdown

CODE:
{safe_code}
"""