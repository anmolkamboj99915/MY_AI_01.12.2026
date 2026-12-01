import re


def decompose_project(user_prompt):
    if not isinstance(user_prompt, str):
        user_prompt = str(user_prompt or "")

    prompt = user_prompt.lower().strip()

    if not prompt:
        return ["core system design"]

    def has_word(word):
        return re.search(rf"\b{re.escape(word)}\b", prompt) is not None

    def has_fragment(word):
        return word in prompt

    tasks = []
    seen = set()

    def add_tasks(new_tasks):
        for t in new_tasks:
            if not isinstance(t, str):
                continue
            t_clean = t.strip().lower()
            if t_clean and t_clean not in seen:
                seen.add(t_clean)
                tasks.append(t_clean)

    # ---- BACKEND ----
    if has_word("api") or has_word("backend"):
        add_tasks(["design api", "create routes", "handle validation"])

    # ---- AUTH ----
    if has_word("auth") or has_word("authentication"):
        add_tasks(["login system", "jwt auth", "user roles"])

    # ---- DATABASE ----
    if (
        has_fragment("database") or
        has_word("db") or
        any(k in prompt for k in ["sql", "mongodb", "postgres", "mysql", "sqlite"])
    ):
        add_tasks(["schema design", "models", "migrations"])

    # ---- FRONTEND ----
    if (
        has_word("frontend") or
        has_word("react") or
        (has_word("ui") and ("design" in prompt or "interface" in prompt))
    ):
        add_tasks(["ui setup", "components", "state management"])

    # ---- DEPLOYMENT ----
    if has_word("deploy") or has_word("deployment"):
        add_tasks(["dockerize", "ci/cd", "hosting setup"])

    # ---- AI SYSTEM ----
    if (
        has_word("ai") or
        has_word("ml") or
        "machine learning" in prompt or
        (has_word("agent") and (has_word("ai") or has_word("llm")))
    ):
        add_tasks(["model integration", "agent logic", "data pipeline"])

    if not tasks:
        tasks.append("core system design")

    return tasks[:50]