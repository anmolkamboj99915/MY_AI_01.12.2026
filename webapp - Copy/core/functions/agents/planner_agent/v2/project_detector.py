import re


def detect_project_type(user_prompt):
    if not isinstance(user_prompt, str):
        user_prompt = str(user_prompt or "")

    prompt = user_prompt.lower().strip()

    if not prompt:
        return "generic"

    def has_word(word):
        return re.search(rf"\b{re.escape(word)}\b", prompt) is not None

    # ---- PRIORITY: AI SYSTEM ----
    if (
        has_word("ai") or
        has_word("ml") or
        "machine learning" in prompt or
        "artificial intelligence" in prompt or
        (has_word("agent") and (has_word("ai") or has_word("llm")))
    ):
        return "ai_system"
    
    # ---- FRONTEND ----
    if (
        has_word("react") or
        has_word("frontend") or
        (has_word("ui") and ("design" in prompt or "interface" in prompt))
    ):
        return "web_app"

    # ---- BACKEND ----
    if (
        has_word("django") or
        has_word("flask") or
        has_word("fastapi") or
        has_word("backend") or
        has_word("api")
    ):
        return "api_backend"

    # ---- CLI ----
    if has_word("cli"):
        return "cli_tool"

    return "generic"