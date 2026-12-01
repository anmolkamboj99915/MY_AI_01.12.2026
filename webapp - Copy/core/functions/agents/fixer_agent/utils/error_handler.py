import os

_MAX_FILES = 10000
_MAX_REASON_LENGTH = 1000


def group_errors(failed_files, failure_reasons):

    if not failed_files or not isinstance(failed_files, (list, set, tuple)):
        return []

    if not isinstance(failure_reasons, dict):
        failure_reasons = {}

    file_errors = {}
    normalized_reasons = {}

    # normalize keys once (safe merge to prevent overwrite)
    for k, v in failure_reasons.items():
        if isinstance(k, str):
            norm_k = os.path.normpath(k)
            if norm_k not in normalized_reasons:
                normalized_reasons[norm_k] = []

            # ✅ FIX: handle list + single values safely
            if isinstance(v, list):
                normalized_reasons[norm_k].extend(v)
            else:
                normalized_reasons[norm_k].append(v)

    # ✅ FIX: ensure consistent lookup
    failure_reasons = normalized_reasons

    count = 0

    for file_path in failed_files:

        if count >= _MAX_FILES:
            break

        if not file_path or not isinstance(file_path, str):
            continue

        normalized_path = os.path.normpath(file_path)

        if normalized_path not in file_errors:
            file_errors[normalized_path] = []

        existing = file_errors[normalized_path]

        # primary lookup
        reasons = failure_reasons.get(normalized_path)

        if not reasons:
            fallback = failure_reasons.get(file_path)
            if fallback is not None:
                reasons = fallback if isinstance(fallback, list) else [fallback]
            else:
                reasons = ["Unknown error"]

        for reason in reasons:
            if not isinstance(reason, str):
                try:
                    reason = str(reason)
                except Exception:
                    reason = "Unserializable error"

            # ✅ FIX: normalize for clustering + learning
            reason = reason.lower().strip()
            reason = reason[:_MAX_REASON_LENGTH]

            if reason not in existing:
                existing.append(reason)

        # ✅ FIX: cap reasons per file
        existing[:] = existing[:10]

        # ✅ FIX: correct counting logic
        count += 1

    # ✅ FIX: convert to pipeline-compatible diagnoses format
    diagnoses = []

    for fp, reasons in file_errors.items():
        diagnoses.append({
            "file": fp,
            "errors": reasons[0] if reasons else "Unknown error",
            "all_errors": reasons,
            "error_context": reasons,
            "fixes": []
        })

    return diagnoses