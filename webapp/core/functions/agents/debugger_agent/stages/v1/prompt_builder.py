from core.functions.logging.logger import log_info


def build_prompt(project_context, file_path, error_message, existing_code, request_id=None):

    def _sanitize(text):
        try:
            text = str(text or "")
            return text.replace("```", "").strip()
        except Exception:
            return ""

    project_context = _sanitize(project_context)
    file_path = _sanitize(file_path)
    error_message = _sanitize(error_message)
    existing_code = _sanitize(existing_code)

    existing_code = existing_code[:4000]
    project_context = project_context[:2000]
    error_message = error_message[:1000]

    # 🔧 FIX 2: avoid empty code block ambiguity
    if not existing_code.strip():
        existing_code = "# No existing code provided"

    if not (project_context or error_message or existing_code):
        log_info(f"Debugger prompt skipped (empty inputs) → {file_path}", request_id=request_id)
        return ""

    log_info(f"Debugger prompt built → {file_path}", request_id=request_id)

    return f"""You are a senior software debugger.

Fix the root cause of the error without changing unrelated logic or structure.

---

Project context:
{project_context}

---

File:
{file_path}

---

Error:
{error_message}

---

Code:
{existing_code}

---

Rules:
- Fix root cause (not surface level)
- Return ONLY code
- No explanation
- No markdown
"""