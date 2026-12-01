import os
from .file_rewriter import rewrite_file


def rewrite_project(resolution_map, index_data, dry_run=True):
    if not isinstance(resolution_map, dict):
        raise TypeError("resolution_map must be a dict")

    if not isinstance(index_data, dict):
        raise TypeError("index_data must be a dict")

    module_to_path = index_data.get("module_to_path")
    if not isinstance(module_to_path, dict):
        raise ValueError("index_data['module_to_path'] must be a dict")

    changed_files = []

    for module, resolutions in sorted(resolution_map.items()):
        if not isinstance(module, str) or not module.strip():
            continue
        module = module.strip().lower()

        file_path = module_to_path.get(module)

        if not isinstance(file_path, str) or not os.path.isfile(file_path):
            continue

        if not isinstance(resolutions, (list, tuple)):
            continue

        # ✅ FIX: sanitize resolutions before passing downstream
        safe_resolutions = [
            r for r in resolutions
            if isinstance(r, dict)
        ]

        if not safe_resolutions:
            continue

        try:
            result = rewrite_file(file_path, safe_resolutions, dry_run)
        except Exception:
            continue

        if isinstance(result, str) and result:
            changed_files.append(result)

    return changed_files