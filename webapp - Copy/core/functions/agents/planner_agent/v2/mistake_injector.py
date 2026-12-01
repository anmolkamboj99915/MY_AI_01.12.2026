import os

from core.functions.memory.planner_agent_memory.planner_learning.knowledge_store import get_top_mistakes

BASE_DIR = os.path.dirname(__file__)

MAX_MISTAKE_LINES = 5
MAX_PROMPT_SIZE = 8000


def load_recent_mistakes(limit=5):
    try:
        data = get_top_mistakes(limit=limit)
        return data if isinstance(data, list) else []
    except Exception:
        return []


def _filter_relevant(mistakes, prompt):
    if not isinstance(prompt, str) or not mistakes:
        return mistakes

    prompt_lower = prompt.lower()

    categories = {
        "api": ["api", "backend", "server"],
        "frontend": ["frontend", "ui", "react", "css"],
        "ai": ["ai", "agent", "llm", "model"]
    }

    matched = []

    all_keywords = [k for keywords in categories.values() for k in keywords]

    for m in mistakes:
        if not isinstance(m, dict):
            continue

        err = str(m.get("error", "")).lower()
        if not err:
            continue

        common = [k for k in all_keywords if k in prompt_lower and k in err]

        if common:
            matched.append(m)

    return matched if matched else mistakes


def _deduplicate(mistakes):
    seen = set()
    unique = []

    for m in mistakes:
        if not isinstance(m, dict):
            continue

        key = str(m.get("error", "")).strip().lower()
        if not key or key in seen:
            continue

        seen.add(key)
        unique.append(m)

    return unique


def _format_mistakes(mistakes):
    lines = []

    for m in mistakes:
        if not isinstance(m, dict):
            continue

        err = m.get("error")
        if not err:
            continue

        err = str(err).strip()
        if not err:
            continue

        try:
            count = int(m.get("count", 1))
        except Exception:
            count = 1

        err = err[:200]

        lines.append(f"- ({count}x) {err}")

    return "\n".join(lines)


def inject_mistakes_into_prompt(prompt):

    if not isinstance(prompt, str) or not prompt.strip():
        return prompt

    prompt = prompt.strip()

    mistakes = load_recent_mistakes(limit=MAX_MISTAKE_LINES * 2)

    if not mistakes:
        return prompt

    mistakes = _filter_relevant(mistakes, prompt)
    mistakes = _deduplicate(mistakes)

    formatted = _format_mistakes(mistakes[:MAX_MISTAKE_LINES])

    if not formatted:
        return prompt

    enhanced = f"""
AVOID THESE PAST MISTAKES:
{formatted}

{prompt}
""".strip()

    if len(enhanced) > MAX_PROMPT_SIZE:
        excess = len(enhanced) - MAX_PROMPT_SIZE

        if excess < len(formatted):
            lines = formatted.split("\n")

            while lines and len("\n".join(lines)) > (len(formatted) - excess):
                lines.pop()

            formatted_trimmed = "\n".join(lines)

            enhanced = f"""
AVOID THESE PAST MISTAKES:
{formatted_trimmed}

{prompt}
""".strip()
        else:
            enhanced = prompt[:MAX_PROMPT_SIZE]

    return enhanced