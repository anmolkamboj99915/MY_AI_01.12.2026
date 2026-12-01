def refine_prompt(original_prompt, error):
    if not isinstance(original_prompt, str):
        original_prompt = str(original_prompt or "")

    if not isinstance(error, str):
        error = str(error or "")

    original_prompt = original_prompt.strip()
    error = error.strip()

    if not error:
        error = "Plan lacks structure, missing files, poor modularization, or incomplete system design."

    error = error[:500].replace('"""', '\\"\\"\\"')
    original_prompt = original_prompt[:6000].replace('"""', '\\"\\"\\"')

    return f"""Previous plan was weak.

ERROR:
{error}

Improve structure quality:
- Better folder structure
- More complete file coverage
- Include configs and modularization
- Ensure production readiness

STRICT OUTPUT RULES (MANDATORY):
- Return ONLY valid JSON
- No explanations
- No markdown
- No extra text
- Do NOT wrap output in code blocks
- Ensure valid JSON syntax

USER REQUEST:
\"\"\"
{original_prompt}
\"\"\"
"""