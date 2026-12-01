import re

def enhance_frontend_plan(plan):
    if not isinstance(plan, dict):
        return plan

    folders = plan.get("folders")

    # preserve iterable inputs (old behavior)
    if isinstance(folders, list):
        pass
    elif isinstance(folders, (tuple, set)):
        folders = list(folders)
    else:
        folders = []

    clean = []
    seen = set()

    for f in folders:
        if isinstance(f, str):
            clean_path = f.strip().replace("\\", "/")
            clean_path = re.sub(r"/+", "/", clean_path)

            if clean_path.startswith("./"):
                clean_path = clean_path[2:]

            if clean_path.endswith("/") and len(clean_path) > 1:
                clean_path = clean_path[:-1]
            key = clean_path.lower()

            if clean_path and key not in seen:
                seen.add(key)
                clean.append(clean_path)

    folder_names = {
        f.split("/")[-1].lower()
        for f in clean
    }

    project_name = plan.get("project_name")

    if isinstance(project_name, str) and project_name.strip():
        project_name = re.sub(r"/+", "/", project_name.strip().replace("\\", "/")).strip("/")
        frontend_path = re.sub(r"/+", "/", f"{project_name}/frontend".strip().replace("\\", "/")).rstrip("/")

        existing_paths = {
            f.lower()
            for f in clean
        }
        if frontend_path.lower() not in existing_paths and "frontend" not in folder_names:
            clean.append(frontend_path)
    else:
        if "frontend" not in folder_names:
            clean.append("frontend")

    plan["folders"] = clean

    return plan
