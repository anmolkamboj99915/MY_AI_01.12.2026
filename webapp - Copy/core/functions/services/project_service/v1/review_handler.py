import os


def run_reviewer(components, project_name, files, context, prompt, steps, warnings, request_id=None):

    steps.append("reviewer")

    if "reviewer" not in components:
        warnings.append("MISSING_REVIEWER")
        return {"issues": []}

    if not files or not isinstance(files, (list, tuple, set)):
        return {"issues": []}

    files_data = []

    base_path = os.path.abspath(project_name)

    for file_path in files:
        try:
            full_path = os.path.abspath(os.path.join(project_name, file_path))

            if not full_path.startswith(base_path):
                continue

            if os.path.exists(full_path):
                try:
                    with open(full_path, "r", encoding="utf-8") as f:
                        files_data.append({"path": full_path, "content": f.read()})
                except Exception:
                    warnings.append(f"File read failed → {file_path}")
                    continue
        except Exception:
            continue

    try:
        result = components["reviewer"].review(files_data, context)
    except Exception:
        return {"issues": []}

    if not isinstance(result, dict):
        return {"issues": []}

    if result.get("issues"):
        warnings.append(f"Reviewer issues: {len(result['issues'])}")

    return result