import re

def enhance_api_plan(plan):
    if not isinstance(plan, dict):
        return plan

    folders = plan.get("folders")

    if not isinstance(folders, list):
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

    project_name = plan.get("project_name")

    if isinstance(project_name, str) and project_name.strip():
        project_name = re.sub(r"/+", "/", project_name.strip().replace("\\", "/")).strip("/")

        api_path = f"{project_name}/api"

        api_clean = api_path.strip().replace("\\", "/")
        api_clean = re.sub(r"/+", "/", api_clean)

        if api_clean.startswith("./"):
            api_clean = api_clean[2:]

        if api_clean.endswith("/") and len(api_clean) > 1:
            api_clean = api_clean[:-1]

        existing_paths = {f.lower() for f in clean}
        folder_names = {
            re.sub(r"/+", "/", f.strip().replace("\\", "/")).rstrip("/").split("/")[-1].lower()
            for f in clean if isinstance(f, str) and f.strip()
        }

        if api_clean.lower() not in existing_paths and "api" not in folder_names:
            clean.append(api_clean)
    else:
        existing_paths = {f.lower() for f in clean}

        folder_names = {
            re.sub(r"/+", "/", f.strip().replace("\\", "/")).rstrip("/").split("/")[-1].lower()
            for f in clean if isinstance(f, str) and f.strip()
        }

        if "api" not in folder_names:
            clean.append("api")

    plan["folders"] = clean

    return plan