from core.functions.logging.logger import log_info, log_warning, log_error


def build_summary(success_files, failed_files, failure_reasons, request_id=None):

    if not isinstance(success_files, list):
        success_files = []

    if not isinstance(failed_files, list):
        failed_files = []

    success_files = list(dict.fromkeys(success_files))
    failed_files = list(dict.fromkeys(failed_files))

    total = len(success_files) + len(failed_files)

    log_info(
        f"Build complete → Success: {len(success_files)}, Failed: {len(failed_files)}",
        request_id=request_id
    )

    if failed_files:

        preview_failed = failed_files[:10]

        log_warning(
            f"Failed files (showing up to 10) → {preview_failed}",
            request_id=request_id
        )

        if len(failed_files) == total:
            log_error(
                "All files failed during build",
                request_id=request_id
            )
        elif len(failed_files) > len(success_files):
            log_warning(
                "Majority of files failed during build",
                request_id=request_id
            )

    if not isinstance(failure_reasons, (dict, list)):
        failure_reasons = {"raw": str(failure_reasons)}

    return {
        "success": success_files,
        "failed": failed_files,
        "failure_reasons": failure_reasons,
        "total": total
    }