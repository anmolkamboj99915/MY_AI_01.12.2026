import os


def get_default_paths(base_dir):
    if not isinstance(base_dir, str) or not base_dir.strip():
        return None

    base_dir = os.path.abspath(os.path.normpath(base_dir))

    if not os.path.isdir(base_dir):
        return None

    path_file = os.path.join(base_dir, "log_backup_path", "project_paths.txt")
    memory_file = os.path.join(base_dir, "import_memory.json")

    # ✅ FIX: normalize outputs for consistency across pipeline
    path_file = os.path.abspath(os.path.normcase(os.path.normpath(path_file)))
    memory_file = os.path.abspath(os.path.normcase(os.path.normpath(memory_file)))

    return {
        "project_root": base_dir,
        "path_file": path_file,
        "memory_file": memory_file
    }