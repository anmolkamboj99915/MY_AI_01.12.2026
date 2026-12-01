def build_prompt(user_prompt):

    if not isinstance(user_prompt, str):
        user_prompt = str(user_prompt or "")

    # clean + safe limit
    user_prompt = user_prompt.strip()[:2000]

    # JSON-safe escaping
    safe_prompt = user_prompt.replace('"""', '\\"\\"\\"')

    return f"""You are a senior software architect.

Generate a project plan in STRICT JSON format.
The JSON MUST strictly match the REQUIRED FORMAT schema.

ABSOLUTE RULES (MUST FOLLOW):
- Output MUST be valid JSON
- NO explanations
- NO markdown
- NO text outside JSON
- NO trailing commas
- ALL keys and strings MUST use double quotes
- EVERY object field MUST be separated by commas
- DO NOT wrap JSON in ``` or any code block
- folders MUST contain meaningful directory names
- files MUST contain valid file paths (not empty or placeholder)
- EVERY file object MUST contain ONLY the key "path" (no "name", no "file", no variations)
- "folders" MUST be an array of strings
- "files" MUST be an array of objects
- ensure production-ready structure

REQUIRED FORMAT:

{{
  "project_name": "string",
  "folders": ["folder1", "folder2"],
  "files": [
    {{
      "path": "relative/path/file.py"
    }}
  ]
}}

USER REQUEST:
\"\"\"
{safe_prompt}
\"\"\"

RETURN ONLY JSON.
"""