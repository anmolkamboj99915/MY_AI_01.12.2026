import json
import os
import re
from core.functions.logging.logger import log_error

BASE_PATH = os.path.dirname(__file__)


def load_pattern(project_type):
    if not isinstance(project_type, str):
        project_type = ""
    project_type = project_type.strip().lower()

    file_map = {
        "django": "patterns/django.json",
        "api_backend": "patterns/fastapi.json",
        "ai_system": "patterns/ai_agent.json",
    }

    file_path = file_map.get(project_type)

    if not file_path:
        return {}

    full_path = os.path.join(BASE_PATH, file_path)

    if not os.path.exists(full_path):
        return {}

    try:
        with open(full_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        if not isinstance(data, dict):
            return {}

        folders = data.get("folders", [])
        files = data.get("files", [])

        if not isinstance(folders, list):
            folders = []
        if not isinstance(files, list):
            files = []

        clean_folders = []
        seen_folders = set()

        for f in folders:
            if isinstance(f, str):
                f = re.sub(r"/+", "/", f.strip().replace("\\", "/"))
                
                if f.startswith("./"):
                    f = f[2:]

                if f.endswith("/") and len(f) > 1:
                    f = f[:-1]

                key = f.lower()
                if f and key not in seen_folders:
                    seen_folders.add(key)
                    clean_folders.append(f)

        clean_files = []
        seen_files = set()

        for f in files:
            if isinstance(f, dict):
                path = f.get("path")
                extra = {
                    k: v for k, v in f.items()
                    if k != "path" and isinstance(k, str) and isinstance(v, (str, int, float, bool, list, dict, type(None)))
                }
            else:
                path = f
                extra = {}

            if isinstance(path, str):
                path = re.sub(r"/+", "/", path.strip().replace("\\", "/"))
                
                if path.startswith("./"):
                    path = path[2:]

                if path.endswith("/") and len(path) > 1:
                    path = path[:-1]

                if not path:
                    continue

                key = path.lower()

                if key not in seen_files:
                    seen_files.add(key)
                    entry = {"path": path}
                    entry.update(extra)
                    clean_files.append(entry)

        result = json.loads(json.dumps(data))
        result["folders"] = clean_folders
        result["files"] = clean_files

        return result

    except Exception as e:
        log_error(f"[PatternLoader] Failed loading pattern → {e}")
        return {}