import os


def get_module_from_path(file_path, project_root):
    if not isinstance(file_path, str) or not file_path.strip():
        raise TypeError("file_path must be a non-empty string")
    if not isinstance(project_root, str) or not project_root.strip():
        raise TypeError("project_root must be a non-empty string")

    file_path = os.path.abspath(os.path.normcase(os.path.normpath(file_path)))
    project_root = os.path.abspath(os.path.normcase(os.path.normpath(project_root)))

    try:
        if os.path.normcase(os.path.commonpath([file_path, project_root])) != project_root:
            return None
    except (ValueError, OSError):
        return None

    if not file_path.endswith(".py"):
        return None

    try:
        rel_path = os.path.relpath(file_path, project_root)
    except (ValueError, OSError):
        return None

    if not isinstance(rel_path, str) or not rel_path:
        return None

    rel_path = rel_path[:-3]

    parts = [
        p.strip().lower()
        for p in rel_path.replace("\\", ".").replace("/", ".").split(".")
        if isinstance(p, str) and p.strip()
    ]

    if not parts:
        return None

    module_path = ".".join(parts)

    root_name = os.path.basename(project_root).lower()

    if module_path == "__init__":
        module_path = root_name
    elif module_path.endswith(".__init__"):
        module_path = module_path[:-9]

    # ✅ FIX: enforce root anchoring for consistency with indexer
    if not module_path.startswith(root_name):
        module_path = f"{root_name}.{module_path}"

    if not module_path or not isinstance(module_path, str):
        return None

    return module_path