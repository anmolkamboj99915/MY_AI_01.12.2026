import re


def enforce_framework_rules(parsed, user_prompt):

    if not isinstance(parsed, dict):
        return {}

    if not isinstance(user_prompt, str):
        user_prompt = str(user_prompt or "")

    parsed = dict(parsed)
    prompt_lower = user_prompt.lower()
    
    def normalize_path(p):
        if not isinstance(p, str):
            return ""

        p = p.strip().replace("\\", "/")
        p = re.sub(r"/+", "/", p)

        if p.startswith("./"):
            p = p[2:]

        if p.endswith("/") and len(p) > 1:
            p = p[:-1]

        return p

    def has_word(word):
        
        return re.search(rf"\b{re.escape(word)}\b", prompt_lower) is not None

    if has_word("django"):

        project_name = parsed.get("project_name", "project")
        if not isinstance(project_name, str) or not project_name.strip():
            project_name = "project"

        project_name = re.sub(r"[^a-zA-Z0-9_]", "_", project_name.strip())[:100]

        parsed["project_name"] = project_name

        app_name = "blog"
        if "auth" in prompt_lower:
            app_name = "accounts"
        elif "shop" in prompt_lower or "ecommerce" in prompt_lower:
            app_name = "shop"
        
        parsed["app_name"] = app_name
    
        required_folders = [
            project_name,
            app_name,
            f"{app_name}/migrations",
            f"templates/{app_name}"
        ]

        required_files = [
            "manage.py",
            f"{project_name}/__init__.py",
            f"{project_name}/settings.py",
            f"{project_name}/urls.py",
            f"{project_name}/wsgi.py",
            f"{project_name}/asgi.py",
            f"{app_name}/models.py",
            f"{app_name}/views.py",
            f"{app_name}/urls.py",
            f"templates/{app_name}/post_list.html"
        ]

        existing_folders = parsed.get("folders", [])
        if not isinstance(existing_folders, list):
            existing_folders = []

        seen_folders = set()
        clean_folders = []

        for f in existing_folders + required_folders:
            if isinstance(f, str):
                f = normalize_path(f)

                key = f.lower()
                if f and key not in seen_folders:
                    seen_folders.add(key)
                    clean_folders.append(f)

        parsed["folders"] = clean_folders

        existing_files = parsed.get("files", [])
        if not isinstance(existing_files, list):
            existing_files = []

        existing_paths = set()
        normalized_files = []

        for f in existing_files:
            if isinstance(f, dict):
                path = f.get("path") or f.get("name")
                extra = {k: v for k, v in f.items() if k not in ("path", "name")}
            else:
                path = f
                extra = {}

            if not isinstance(path, str):
                continue

            norm = normalize_path(path)
            
            if not norm:
                continue

            key = norm.lower()

            if norm and key not in existing_paths:
                existing_paths.add(key)
                entry = {"path": norm}
                entry.update(extra)  # preserve metadata
                normalized_files.append(entry)

        for req in required_files:
            norm_req = normalize_path(req)
            key = norm_req.lower()

            if norm_req and key not in existing_paths:
                existing_paths.add(key)
                normalized_files.append({"path": norm_req})

        parsed["files"] = normalized_files

    return parsed