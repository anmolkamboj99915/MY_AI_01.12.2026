from core.functions.logging.logger import log_error
from core.functions.memory.planner_agent_memory.planner_learning.knowledge_store import store_mistake


def process_reviewer_feedback(review, user_prompt):
    if not isinstance(review, dict):
        return

    issues = review.get("issues", [])
    if not isinstance(issues, list):
        return

    issues = issues[:50]

    if not isinstance(user_prompt, str):
        user_prompt = str(user_prompt or "")
    user_prompt = user_prompt.strip()[:1000]

    seen = set()

    for issue in issues:
        if issue is None:
            continue

        issue_str = str(issue).strip()
        if not issue_str:
            continue

        err = issue_str[:500]
        key = err.lower()

        if key in seen:
            continue
        seen.add(key)

        try:
            store_mistake({
                "error": err,
                "source": "reviewer",
                "input": user_prompt
            })
        except Exception as e:
            log_error(f"[FeedbackProcessor] Reviewer store failed → {e}")


def process_debugger_feedback(debug_result, plan):
    if not isinstance(debug_result, dict):
        return

    errors = debug_result.get("errors", [])
    if not isinstance(errors, list):
        return

    errors = errors[:50]

    plan_name = plan.get("project_name") if isinstance(plan, dict) else None

    if isinstance(plan_name, str) and plan_name.strip():
        plan_name = plan_name.strip()[:200]
    else:
        plan_name = "unknown"

    seen = set()

    for err in errors:
        if err is None:
            continue

        err_str = str(err).strip()
        if not err_str:
            continue

        error_text = err_str[:500]
        key = error_text.lower()

        if key in seen:
            continue
        seen.add(key)

        try:
            store_mistake({
                "error": error_text,
                "source": "debugger",
                "plan": plan_name,
                "input": plan_name
            })
        except Exception as e:
            log_error(f"[FeedbackProcessor] Debugger store failed → {e}")