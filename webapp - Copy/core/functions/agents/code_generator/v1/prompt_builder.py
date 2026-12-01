from core.functions.logging.logger import log_info


def _sanitize(text, limit):
    if not isinstance(text, str):
        try:
            text = str(text or "")
        except Exception:
            text = repr(text)

    if len(text) > limit * 2:
        text = text[:limit * 2]

    text = text.replace("```", "")
    text = text.replace('"""', "")
    text = text.replace("\x00", "")

    text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = text.split("\n")

    cleaned_lines = []
    for line in lines:
        if line.strip() == "":
            cleaned_lines.append("")
        else:
            cleaned_lines.append(line.rstrip())

    text = "\n".join(cleaned_lines)

    text = "".join(ch for ch in text if ch.isprintable() or ch == "\n")

    return text[:limit]


def _extract_path(file_path):
    try:
        if isinstance(file_path, dict):
            path = str(file_path.get("path") or "").strip()[:300]
        else:
            path = str(file_path or "").strip()[:300]

        # ✅ FIXED validation
        if (
            not path
            or path in {".", ".."}
            or any(x in path for x in ["..", "/", "\\"])
        ):
            return ""

        return path
    except Exception:
        return ""


def build_prompt(
    file_path,
    project_prompt,
    project_context,
    knowledge,
    previous_context=None
):
    safe_path = _extract_path(file_path)

    if not safe_path:
        safe_path = "unknown_file.py"
        log_info("File path missing, using fallback")

    orig_ctx_len = len(str(project_context or ""))
    orig_kn_len = len(str(knowledge or ""))

    project_prompt = _sanitize(project_prompt, 2000).strip()
    project_context = _sanitize(project_context, 3000).strip()

    if not project_prompt:
        project_prompt = "No project description provided."

    if not project_context:
        project_context = "No project context available."

    prompt = f"""
You are a senior software engineer generating production-ready code.

STRICT INSTRUCTIONS:
- You MUST follow the project context exactly
- You MUST ensure consistency with existing files
- You MUST NOT change architecture or structure
- You MUST NOT add explanations or markdown
- You MUST return ONLY raw code

PROJECT DESCRIPTION:
{project_prompt}

PROJECT CONTEXT (IMPORTANT - FOLLOW STRICTLY):
{project_context}
"""

    if previous_context and isinstance(previous_context, str) and previous_context.strip():
        safe_context = _sanitize(previous_context, 2000)

        prompt += f"""
PREVIOUS PROJECT FILES CONTEXT (IMPORTANT FOR CONSISTENCY):
{safe_context}
"""

    if knowledge and isinstance(knowledge, str):
        kn_clean = knowledge.strip()
        ctx_clean = project_context or ""

        if (
            kn_clean.lower() not in {"none", "null", "{}", "[]", "n/a", "undefined"}
            and len(kn_clean) > 20
            and kn_clean[:200] not in ctx_clean
        ):
            safe_knowledge = _sanitize(knowledge, 2000)

            prompt += f"""
CRITICAL TECHNICAL KNOWLEDGE (HIGH PRIORITY — MUST FOLLOW IF RELEVANT):
{safe_knowledge}
"""

    TAIL = """
OUTPUT RULES:
- ONLY code
- NO markdown
- NO explanations
- NO comments outside code
"""

    prompt += f"""
TARGET FILE:
{safe_path}

REQUIREMENTS:
- Code must be complete and executable
- Do NOT leave placeholders
- Do NOT omit imports
- Ensure correct syntax
- Ensure compatibility with project context
{TAIL}
"""

    if len(prompt.strip()) < 100:
        log_info("Prompt too small, using fallback")
        return "Generate valid Python code."

    MAX_PROMPT_SIZE = 8000
    if len(prompt) > MAX_PROMPT_SIZE:
        core = prompt[:MAX_PROMPT_SIZE - len(TAIL)]

        if "TARGET FILE" not in core:
            core = core[: int(len(core) * 0.8)]

        prompt = core + TAIL
        log_info("Prompt truncated with safe tail")

    if "TARGET FILE" not in prompt or "OUTPUT RULES" not in prompt:
        log_info("Prompt integrity issue detected, using fallback")
        return "Generate valid Python code."

    safe_prev_len = len(previous_context) if isinstance(previous_context, str) else 0

    log_info(
        f"Prompt built (len={len(prompt)}) | file={safe_path} | "
        f"ctx={orig_ctx_len} | mem={min(safe_prev_len, 3000)} | "
        f"kn={orig_kn_len}"
    )

    return prompt