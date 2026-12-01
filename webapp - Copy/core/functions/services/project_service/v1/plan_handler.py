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

        return plan

    except Exception as e:
        errors.append(str(e))
        logger.error(f"Planner failed → {e}", extra={"request_id": request_id})
        raise