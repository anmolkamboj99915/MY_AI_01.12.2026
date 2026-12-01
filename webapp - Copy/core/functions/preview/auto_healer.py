from core.functions.services.project_service.v1.validation_handler import run_validation_and_fix
from core.functions.logging.logger.logger import log_error


def fix_project(components, project_name, context, error_message=None):
    if not components or not project_name or not isinstance(project_name, str):
        log_error("[AUTO_HEALER] Invalid input")
        return None

    try:
        safe_error = str(error_message) if error_message else None

        return run_validation_and_fix(
            components=components,
            project_name=project_name,
            review_result={"issues": []},
            prompt=f"Fix runtime error: {safe_error}" if safe_error else "Fix runtime error",
            context=context,
            steps=[],
            warnings=[],
            errors=[safe_error] if safe_error else []
        )

    except Exception as e:
        log_error(f"[AUTO_HEALER ERROR] {e}")
        return None