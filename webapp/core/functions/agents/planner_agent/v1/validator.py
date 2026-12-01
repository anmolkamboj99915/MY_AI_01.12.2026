import re


def validate_structure(parsed):

    # ================= ROOT VALIDATION =================
    if not isinstance(parsed, dict):
        raise ValueError("Planner output is not a dictionary")

    # ================= PROJECT NAME =================
    project_name = parsed.get("project_name")

    if not isinstance(project_name, str) or not project_name.strip():
        raise ValueError("Invalid or missing project_name")

    project_name = project_name.strip()[:200]

    # ================= FILES VALIDATION =================
    files = parsed.get("files")

    if files is None:
        files = []

    if not isinstance(files, list):
        raise ValueError("Invalid files format")

    if not files:
        raise ValueError("No files provided in project structure")

    seen_paths = set()
    validated_files = []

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

    for idx, file in enumerate(files):

        # support both dict and string (new improvement)
        if isinstance(file, dict):
            path = file.get("path") or file.get("name")
            content = file.get("content")
            extra = {k: v for k, v in file.items() if k not in ("path", "name", "content")}
        else:
            path = file
            content = None
            extra = {}

        # ---- path validation ----
        if not isinstance(path, str):
            raise ValueError(f"Invalid file path at index {idx}")

        path = normalize_path(path)

        if not path:
            raise ValueError(f"Invalid file path at index {idx}")
        
        # ---- enforce file must have extension ----
        filename = path.split("/")[-1]

        # allow special files like .env, Dockerfile, Makefile
        if "." not in filename and not filename.startswith(".") and filename.lower() not in {"dockerfile", "makefile"}:
            raise ValueError(f"File missing extension: {path}")

        key = path.lower()

        if key in seen_paths:
            continue

        seen_paths.add(key)

        # ---- content validation ----
        if content is not None:
            if not isinstance(content, str):
                raise ValueError(f"Invalid content for file: {path}")
            if not content.strip():
                content = None
            else:
                if len(content) > 5000:
                    truncated = content[:5000]
                    if "\n" in truncated:
                        content = truncated.rsplit("\n", 1)[0]
                    else:
                        content = truncated

        file_entry = {"path": path}

        if content is not None:
            file_entry["content"] = content

        # preserve extra metadata (old behavior compatibility)
        if extra:
            file_entry.update(extra)

        validated_files.append(file_entry)

    # ================= FOLDER VALIDATION =================
    folders = parsed.get("folders")

    if folders is None:
        folders = []

    if not isinstance(folders, list):
        raise ValueError("Folders must be a list")

    seen = set()
    normalized_folders = []

    for idx, folder in enumerate(folders):

        if not isinstance(folder, str):
            raise ValueError(f"Invalid folder at index {idx}")

        clean = normalize_path(folder)

        if not clean:
            continue

        key = clean.lower()

        if key not in seen:
            seen.add(key)
            normalized_folders.append(clean)

    # ---- prevent folder/file collision ----
    file_paths = {
        normalize_path(
            f["path"] if f["path"].lower().startswith(project_name.lower() + "/")
            else f"{project_name}/{f['path']}"
        ).lower()
        for f in validated_files
    }
    clean_folders_final = []

    for folder in normalized_folders:
        root = project_name.lower()
        folder_norm = normalize_path(folder)

        if folder_norm.lower().startswith(root + "/") or folder_norm.lower() == root:
            key = folder_norm.lower()
        else:
            key = normalize_path(f"{project_name}/{folder_norm}").lower()

        # skip if folder matches file
        if key in file_paths:
            continue

        name = folder_norm.split("/")[-1]

        # skip only if it clearly looks like a file (has extension AND not hidden folder)
        if "." in name and not name.startswith(".") and len(name.split(".")) > 1:
            continue

        clean_folders_final.append(folder_norm)

    normalized_folders = clean_folders_final
    
    folder_set = {f.lower() for f in normalized_folders}

    for f in validated_files:
        path = f["path"]

        # 🔥 ensure path is in root space BEFORE expansion
        if not path.lower().startswith(project_name.lower() + "/"):
            path = f"{project_name}/{path}"

        parts = normalize_path(path).split("/")[:-1]
        current = ""
        MAX_DEPTH = 20 

        for part in parts[:MAX_DEPTH]:
            current = f"{current}/{part}" if current else part
            current = normalize_path(current)

            key = current.lower()
            if key not in folder_set:
                folder_set.add(key)
                normalized_folders.append(current)

    # ---- final folder dedup safety ----
    final_seen = set()
    final_folders = []

    for f in normalized_folders:
        key = f.lower()
        if key not in final_seen:
            final_seen.add(key)
            final_folders.append(f)

    normalized_folders = final_folders
    
    # ---- final normalization pass (critical consistency layer) ----
    normalized_clean = []
    seen_norm = set()

    for f in normalized_folders:
        clean = normalize_path(f)
        key = clean.lower()

        if clean and key not in seen_norm:
            seen_norm.add(key)
            normalized_clean.append(clean)

    normalized_folders = normalized_clean

    # ---- enforce explicit root folder presence (STRICT) ----
    root_exists = any(f.lower() == project_name.lower() for f in normalized_folders)

    if not root_exists:
        normalized_folders = [project_name] + [
            f for f in normalized_folders if f.lower() != project_name.lower()
        ]
        
    # ---- ensure all folders are under project root ----
    rebased_folders = []

    for f in normalized_folders:
        root = project_name.lower()
        f_lower = f.lower()

        if not (f_lower == root or f_lower.startswith(root + "/")):
            rebased_folders.append(f"{project_name}/{f}")
        else:
            rebased_folders.append(f)

    normalized_folders = rebased_folders
    
    # ---- post-rebase dedup (CRITICAL) ----
    final_seen = set()
    final_folders = []

    for f in normalized_folders:
        key = f.lower()
        if key not in final_seen:
            final_seen.add(key)
            final_folders.append(f)

    normalized_folders = final_folders
    
    # ---- ensure all files are under project root ----
    rebased_files = []

    for f in validated_files:
        path = f["path"]

        new_entry = dict(f)

        if not path.lower().startswith(project_name.lower() + "/"):
            path = f"{project_name}/{path}"

        # ---- normalize AFTER rebasing (CRITICAL) ----
        path = normalize_path(path)

        new_entry["path"] = path

        rebased_files.append(new_entry)

    validated_files = rebased_files
    
    # ---- final absolute normalization (LAST LINE DEFENSE) ----
    final_clean = []
    seen_final = set()

    for f in normalized_folders:
        clean = normalize_path(f)
        key = clean.lower()

        if clean and key not in seen_final:
            seen_final.add(key)
            final_clean.append(clean)

    normalized_folders = final_clean

    
    # ================= FINAL ASSIGN =================
    parsed["project_name"] = project_name
    parsed["files"] = validated_files
    if not validated_files:
        raise ValueError("All files removed during validation (invalid or duplicates)")
    parsed["folders"] = normalized_folders

    return parsed