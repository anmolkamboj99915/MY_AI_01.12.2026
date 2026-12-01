def build_prompt(file_path, content):

    if not isinstance(file_path, str):
        file_path = str(file_path or "")

    if not isinstance(content, str):
        content = str(content or "")

    safe_file_path = file_path.replace('"', '\\"')
    safe_content = content.replace('"', '\\"')

    return f"""
You are a senior software reviewer.

Analyze the following code and identify issues.

Focus on:
- missing imports
- bad practices
- logical mistakes
- inconsistent structure

Return ONLY JSON in this format:

{{
  "issues": [
    {{
      "problem": "string",
      "severity": "low" | "medium" | "high"
    }}
  ]
}}

RULES:
- Output MUST be valid JSON
- DO NOT wrap JSON in ``` or any code block
- NO explanations
- "issues" MUST be present (can be empty list [])

File: {safe_file_path}

Code:
{safe_content}
"""