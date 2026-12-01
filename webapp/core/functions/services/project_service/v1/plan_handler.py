from core.functions.logging.logger.logger import logger


def run_planner(components, prompt, steps, errors, request_id=None):

    steps.append("planner")

    logger.info("Step started → planner", extra={"request_id": request_id})

    if "planner" not in components:
        logger.error("Missing component → planner", extra={"request_id": request_id})
        errors.append("MISSING_PLANNER")
        return None

    if not prompt or not isinstance(prompt, str):
        logger.error("Invalid prompt provided", extra={"request_id": request_id})
        errors.append("INVALID_PROMPT")
        return None

    try:
        plan = components["planner"].create_plan(prompt)

        if not plan or not isinstance(plan, dict):
            logger.error("Invalid plan generated", extra={"request_id": request_id})
            errors.append("INVALID_PLAN")
            return None

        if "error" in plan:
            logger.error(
                f"Planner returned error plan â†’ {plan.get('error')}",
                extra={"request_id": request_id}
            )
            errors.append(str(plan.get("error") or "INVALID_PLAN"))
            return None

        project_name = plan.get("project_name")
        files = plan.get("files")

        if not isinstance(project_name, str) or not project_name.strip():
            logger.error("Planner returned plan without project_name", extra={"request_id": request_id})
            errors.append("PLAN_MISSING_PROJECT_NAME")
            return None

        if not isinstance(files, list) or not files:
            logger.error("Planner returned plan without files", extra={"request_id": request_id})
            errors.append("PLAN_MISSING_FILES")
            return None

        return plan

    except Exception as e:
        errors.append(str(e))
        logger.error(f"Planner failed → {e}", extra={"request_id": request_id})
        raise
