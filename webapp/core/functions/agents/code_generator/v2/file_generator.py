import json
import os

from core.functions.logging.logger import log_info, log_error
from .context_builder import ContextBuilder


class FileGenerator:
    """
    File-level Code Generator (v2)
    """

    def __init__(self, llm):
        if not hasattr(llm, "generate"):
            raise ValueError("Invalid LLM: missing generate() method")

        self.llm = llm
        self.context_builder = ContextBuilder()

    def _safe_str(self, value):
        try:
            if isinstance(value, dict):
                return "\n".join(f"{k}: {v}" for k, v in value.items())
            return str(value or "")
        except Exception:
            return ""

    def _extract_code(self, response):
        """Extract best possible code block safely"""
        if not isinstance(response, str):
            return ""

        if "```" in response:
            parts = response.split("```")
            candidates = []

            for part in parts:
                clean = part.strip()

                # ✅ FIX: remove language tag
                lines = clean.splitlines()
                if lines and lines[0].strip().lower() in ["python", "javascript", "js", "ts"]:
                    clean = "\n".join(lines[1:])

                # ✅ FIX: stricter detection
                if any(k in clean for k in ["def ", "class ", "import ", "from ", "if __name__"]):
                    candidates.append(clean)

            if candidates:
                return max(candidates, key=lambda x: len(x.strip()))  # ✅ FIX: avoid wrong longest match

        clean = response.strip()

        if any(k in clean for k in ["def ", "class ", "import ", "from ", "if __name__"]):
            return clean

        return ""

    def _strip_code_fence(self, text):
        clean = text.strip()
        lines = clean.splitlines()

        if lines:
            first = lines[0].strip().lower()
            language_tags = {
                "python", "py", "javascript", "js", "typescript", "ts",
                "html", "css", "json", "txt", "text", "bash", "shell",
                "markdown", "md"
            }

            if first in language_tags:
                clean = "\n".join(lines[1:]).strip()

        return clean

    def _extract_json_code(self, response):
        try:
            data = json.loads(response)
        except Exception:
            return ""

        if not isinstance(data, dict):
            return ""

        for key in ("code", "content", "file_content", "source"):
            value = data.get(key)
            if isinstance(value, str):
                return value.strip()

        return ""

    def _extract_code(self, response, file_path=""):
        """Extract best possible file content safely."""
        if not isinstance(response, str):
            return ""

        response = response.strip()

        json_code = self._extract_json_code(response)
        if json_code:
            return json_code

        filename = os.path.basename(str(file_path or "")).lower()

        if filename == "__init__.py":
            return "# Package marker\n"

        if "```" in response:
            candidates = [
                self._strip_code_fence(part)
                for part in response.split("```")
            ]
            candidates = [c for c in candidates if c]

            if candidates:
                return max(candidates, key=lambda x: len(x.strip()))

        return response

    def _build_prompt(self, file_path, project_prompt, context):
        return f"""
You are an expert software engineer.

Generate complete, working code for the file below.

FILE: {file_path}

PROJECT DESCRIPTION:
{project_prompt}

CONTEXT:
{context}

RULES:
- Output ONLY code
- No explanations
- No markdown
- Code must be complete and runnable
""".strip()

    def generate(
        self,
        file_path,
        plan,
        project_prompt="",
        project_context=None,
        request_id=None,
        job_id=None
    ):
        try:
            if not file_path:
                raise ValueError("Missing file_path")

            project_ctx = self.context_builder.build_project_context(plan if isinstance(plan, dict) else {})

            file_ctx = self.context_builder.build_file_context(
                project_ctx,
                file_path
            )

            injected_context = self.context_builder.build_prompt_context(file_ctx)

            # ✅ FIX: ensure valid string
            if not isinstance(injected_context, str):
                injected_context = ""

            full_context = "\n\n".join(
                part for part in [
                    self._safe_str(project_context),
                    injected_context
                ] if part
            )

            if len(full_context) > 6000:
                full_context = full_context[:6000]

            prompt = self._build_prompt(
                file_path,
                project_prompt,
                full_context
            )

            log_info(
                f"[FILE_GENERATOR] Generating → {file_path}",
                request_id=request_id,
                job_id=job_id
            )

            response = None

            for attempt in range(2):
                modified_prompt = prompt  # ✅ FIX: defined before try

                try:
                    if attempt > 0:
                        modified_prompt += """

IMPORTANT:
- Previous attempt failed
- Fix all issues strictly
- Ensure correct imports
- Ensure no syntax errors
"""

                    response = self.llm.generate(modified_prompt)

                    if response:
                        break

                except TypeError:
                    response = self.llm.generate(str(modified_prompt))
                    if response:
                        break

            if not response:
                raise ValueError("Empty LLM response")

            if not isinstance(response, str):
                response = str(response)

            response = self._extract_code(response, file_path)

            log_info(
                f"[FILE_GENERATOR] Generated → {file_path}",
                request_id=request_id,
                job_id=job_id
            )

            return response

        except Exception as e:
            log_error(
                f"[FILE_GENERATOR] Generation failed → {file_path} → {e}",
                request_id=request_id,
                job_id=job_id,
                exc=e
            )
            return ""
