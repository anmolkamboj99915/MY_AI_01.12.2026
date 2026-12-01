import re

def merge_pattern(parsed, pattern):
    if not isinstance(parsed, dict):
        return parsed

    if not isinstance(pattern, dict):
        return parsed

    # ---- FOLDERS ----
    parsed_folders = parsed.get("folders", [])
    pattern_folders = pattern.get("folders", [])

    if not isinstance(parsed_folders, list):
        parsed_folders = [parsed_folders] if parsed_folders else []

    if not isinstance(pattern_folders, list):
        pattern_folders = [pattern_folders] if pattern_folders else []

    clean_folders = []
    seen_folders = set()

    for f in parsed_folders + pattern_folders:
        if isinstance(f, str):
            f = re.sub(r"/+", "/", f.strip().replace("\\", "/"))

            if f.startswith("./"):
                f = f[2:]

            if f.endswith("/") and len(f) > 1:
                f = f[:-1]
            
            if f in {"", "/", ".", "./"}:
                continue
            
            key = f.lower()
            if f and key not in seen_folders:
                seen_folders.add(key)
                clean_folders.append(f)

    parsed["folders"] = clean_folders

    # ---- FILES ----
    parsed_files = parsed.get("files", [])
    pattern_files = pattern.get("files", [])

    if not isinstance(parsed_files, list):
        parsed_files = [parsed_files] if isinstance(parsed_files, dict) else []

    if not isinstance(pattern_files, list):
        pattern_files = [pattern_files] if isinstance(pattern_files, dict) else []

    def normalize_path(p):
        if not isinstance(p, str):
            return ""

        p = p.strip().replace("\\", "/")
        p = re.sub(r"/+", "/", p)

        if p.startswith("./"):
            p = p[2:]

        if p.endswith("/") and len(p) > 1:
            p = p[:-1]

        if p in {"", "/", ".", "./"}:
            return ""

        return p

    file_map = {}

    for f in parsed_files + pattern_files:
        if isinstance(f, dict):
            path = f.get("path")
            extra = {
                k: v for k, v in f.items()
                if k != "path"
                and isinstance(k, str)
                and isinstance(v, (str, int, float, bool, list, dict, type(None)))
            }
        else:
            path = f
            extra = {}

        if not isinstance(path, str):
            continue

        path = normalize_path(path)
        if not path:
            continue

        key = path.lower()

        if key not in file_map:
            file_map[key] = {"path": path, **extra}
        else:
            existing = file_map[key]
            if isinstance(extra, dict):
                for k, v in extra.items():
                    if k not in existing:
                        existing[k] = v

    parsed["files"] = list(file_map.values())

    return parsed
