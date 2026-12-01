from core.functions.logging.logger import log_info


def build_prompt(
    original_prompt,
    project_context,
    file_path,
    error_reason,
    existing_code,
    request_id=None
):

    original_prompt = original_prompt if isinstance(original_prompt, str) else str(original_prompt or "")
    project_context = project_context if isinstance(project_context, str) else str(project_context or "")
    file_path = file_path if isinstance(file_path, str) else str(file_path or "")
    error_reason = error_reason if isinstance(error_reason, str) else str(error_reason or "")
    existing_code = existing_code if isinstance(existing_code, str) else str(existing_code or "")

    if not file_path:
        file_path = "unknown_file"

    existing_code = existing_code[:4000]
    project_context = project_context[:2000]
    original_prompt = original_prompt[:1500]
    error_reason = error_reason[:1000]

    # secure wrapping
    if existing_code.strip():
        existing_code = f"<CODE>\n{existing_code}\n</CODE>"
    else:
        existing_code = "<CODE>\n# EMPTY FILE\n</CODE>"

    error_reason = f"<ERROR>\n{error_reason}\n</ERROR>"

    log_info(f"Fixer prompt built for {file_path}", request_id=request_id)

    return f"""
You are a senior software engineer.

Fix the following file.

Project description:
{original_prompt}

Project context:
{project_context}

File path:
{file_path}

Errors:
{error_reason}

Current code:
{existing_code}

Rules:
- Fix ALL issues without changing unrelated logic or structure
- Preserve existing structure unless necessary
- DO NOT remove working code
- Return ONLY raw code (no markdown, no backticks)
- Do NOT include explanations or comments
- Ensure code is complete and runnable
- If unsure, return the minimally corrected version
"""