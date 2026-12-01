from core.functions.logging.logger.logger import log_info, log_error
from core.functions.agents.fixer_agent.utils.file_handler import (
    make_file_loader,
    make_file_writer,
)


def _extract_file_path_from_error(err):
    if not isinstance(err, str):
        return "unknown"

    if "Runtime error in " in err:
        file_path = err.split("Runtime error in ", 1)[1].split("→", 1)[0].strip()
        if ".py" in file_path:
            return file_path.split(".py", 1)[0] + ".py"
        return file_path or "unknown"

    if "Syntax error in " in err:
        file_path = err.split("Syntax error in ", 1)[1].split("→", 1)[0].strip()
        return file_path or "unknown"

    if ".py" in err:
        return err.split(".py", 1)[0] + ".py"

    return "unknown"


def run_validation_and_fix(
    components,
    project_name,
    review_result,
    prompt,
    context,
    steps,
    warnings,
    errors,
    request_id=None,
    job_id=None
):

    if "validator" not in components or "fixer" not in components:
        log_error("Missing validator/fixer component", request_id=request_id, job_id=job_id)
        errors.append("MISSING_COMPONENTS")
        return {"valid": False, "errors": ["Missing components"]}

    validator = components["validator"]
    fixer = components["fixer"]

    max_attempts = 3
    validation = {"valid": False, "errors": []}

    for attempt in range(max_attempts):

        steps.append("validator")

        log_info(
            f"Validation attempt {attempt+1} → {project_name}",
            request_id=request_id,
            job_id=job_id
        )

        validation = validator.validate(project_name)

        if not isinstance(validation, dict):
            log_error(
                "Validator returned invalid response",
                request_id=request_id,
                job_id=job_id
            )
            errors.append("Invalid validator response")
            return {"valid": False, "errors": ["Invalid validator response"]}

        is_valid = validation.get("valid", False)
        errors_raw = validation.get("errors")
        validation_errors = errors_raw if isinstance(errors_raw, list) else []

        # 🔥 ensure reviewer result is fresh before success decision
        if "reviewer" in components:
            try:
                review_result = components["reviewer"].review(project_name)
            except Exception:
                review_result = {}

        issues = review_result.get("issues") if isinstance(review_result, dict) else []

        if is_valid and not validation_errors and not issues:
            log_info(
                "Validation passed successfully",
                request_id=request_id,
                job_id=job_id
            )
            return validation
        
        if not validation_errors:
            log_error(
                "Validation failed but no errors provided",
                request_id=request_id,
                job_id=job_id
            )
            errors.append("Validator returned no errors")
            continue

        # ---------------- PREPARE FIX ----------------
        steps.append("fixer")

        failed_files = []
        failure_reasons = {}

        for err in validation_errors:
            try:
                file_path = _extract_file_path_from_error(err)

                if isinstance(err, str):
                    if file_path == "unknown" and "→" in err:
                        file_path = err.split("→")[0].replace("Syntax error in ", "").strip()
                    elif file_path == "unknown" and ".py" in err:
                        file_path = err.split(".py")[0] + ".py"

                if file_path != "unknown":
                    if file_path not in failure_reasons:
                        failed_files.append(file_path)
                    failure_reasons[file_path] = err

            except Exception as parse_error:
                log_error(
                    f"Error parsing validation error → {err}",
                    request_id=request_id,
                    job_id=job_id,
                    exc=parse_error
                )

        if not failed_files:
            log_error(
                "No valid files to fix from validation errors",
                request_id=request_id,
                job_id=job_id
            )
            errors.append("No fixable files detected")
            continue

        log_info(
            f"Fix attempt {attempt+1} for {len(failed_files)} files",
            request_id=request_id,
            job_id=job_id
        )

        # ---------------- FIX EXECUTION ----------------
        try:
            fixer.fix(
                project_name,
                {
                    "diagnoses": [
                        {
                            "file": f,
                            "error": failure_reasons.get(f, "")
                        } for f in failed_files
                    ]
                },
                project_context=context,
                file_loader=make_file_loader(project_name),
                file_writer=make_file_writer(project_name, request_id=request_id),
                request_id=request_id
            )

        except Exception as e:
            log_error(
                "Fixer execution failed",
                request_id=request_id,
                job_id=job_id,
                exc=e
            )
            errors.append(str(e))
        # 🔥 refresh review result after fix
        if "reviewer" in components:
            try:
                review_result = components["reviewer"].review(project_name)
            except Exception:
                pass
    # ---------------- FINAL FAILURE ----------------
    log_error(
        "Validation failed after max attempts",
        request_id=request_id,
        job_id=job_id
    )

    return validation
