import os
import tempfile
from .line_rewriter import rewrite_line


def rewrite_file(file_path, resolutions, dry_run=True):
    if not isinstance(file_path, str) or not file_path.strip():
        raise TypeError("file_path must be a string")

    if not isinstance(resolutions, (list, tuple)):
        raise TypeError("resolutions must be a list or tuple")

    if not os.path.isfile(file_path):
        return None

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            lines = f.readlines()

        original_lines = lines.copy()
        updated = False

        valid_resolutions = []
        for res in resolutions:
            if not isinstance(res, dict):
                continue

            lineno = res.get("lineno")
            if not isinstance(lineno, int) or lineno <= 0:
                continue

            original = res.get("original")
            resolved = res.get("resolved")

            if not isinstance(original, str) or not isinstance(resolved, str):
                continue

            original = original.strip()
            resolved = resolved.strip()

            if not resolved or original == resolved:
                continue

            valid_resolutions.append({
                "lineno": lineno,
                "original": original,
                "resolved": resolved,
                "type": res.get("type") if isinstance(res.get("type"), str) else None
            })

        for res in sorted(valid_resolutions, key=lambda x: x["lineno"]):
            original = res["original"]
            resolved = res["resolved"]
            lineno = res["lineno"]
            imp_type = res["type"]

            idx = lineno - 1

            if idx < 0 or idx >= len(lines):
                continue

            line_text = lines[idx]

            if (
                "import (" in line_text or
                line_text.strip().endswith("(") or
                line_text.rstrip().endswith("\\")
            ):
                continue

            old_line = lines[idx]
            new_line = rewrite_line(old_line, original, resolved, imp_type)

            if isinstance(new_line, str) and new_line != old_line:
                lines[idx] = new_line
                updated = True

        if updated:
            if not dry_run:
                backup_path = file_path + ".bak"

                try:
                    if not os.path.exists(backup_path):
                        with open(backup_path, "w", encoding="utf-8") as bf:
                            bf.writelines(original_lines)
                except Exception:
                    pass

                dir_name = os.path.dirname(file_path) or None
                temp_path = None

                try:
                    with tempfile.NamedTemporaryFile(
                        mode="w",
                        delete=False,
                        dir=dir_name,
                        encoding="utf-8"
                    ) as tmp_file:
                        tmp_file.writelines(lines)
                        temp_path = tmp_file.name

                    os.replace(temp_path, file_path)

                finally:
                    if temp_path and os.path.exists(temp_path):
                        try:
                            os.remove(temp_path)
                        except Exception:
                            pass

            return file_path

    except Exception as e:
        raise RuntimeError(f"[REWRITER ERROR] {file_path}: {e}")

    return None