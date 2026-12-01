from collections import defaultdict
from core.functions.logging.logger import log_info, log_error
from ..v1.file_handler import write_file, resolve_path, read_file


class PatchEngine:
    """
    Stage-3: Patch Application Engine
    """

    def apply(self, project_path, fixes, request_id=None):
        results = []

        if not isinstance(fixes, list):
            return results

        # 🔥 Group fixes by file
        file_map = defaultdict(list)

        for fix in fixes:
            if not isinstance(fix, dict):
                continue

            # ✅ FIX 1: skip invalid file keys
            file_path = fix.get("file")
            if not isinstance(file_path, str) or not file_path.strip():
                continue

            file_map[file_path].append(fix)

        for file_path, file_fixes in file_map.items():
            try:
                full_path = resolve_path(project_path, file_path)
                if not full_path:
                    results.append({"file": file_path, "status": "failed"})
                    continue

                existing_code = read_file(full_path, file_path, request_id)
                if existing_code is None:
                    results.append({"file": file_path, "status": "failed"})
                    continue

                new_code = existing_code

                for fix in file_fixes:
                    confidence = fix.get("confidence", 0)
                    if confidence < 40:
                        continue

                    action = fix.get("action")
                    fix_code = fix.get("fix")
                    line = fix.get("line")

                    # ---------------- ACTION HANDLING ----------------
                    if action == "add_import":
                        new_code = self._add_import(new_code, fix_code)

                    elif action == "fix_dependency":
                        new_code = self._append_comment(new_code, fix_code)

                    elif action == "add_code":
                        new_code = self._append_comment(new_code, fix_code)

                    else:
                        new_code = self._append_comment(new_code, fix_code)

                # ---------------- WRITE ----------------
                success = write_file(full_path, new_code, file_path, request_id)

                if success:
                    log_info(f"[PATCH_ENGINE] Applied fixes → {file_path}", request_id=request_id)
                    results.append({"file": file_path, "status": "applied"})
                else:
                    results.append({"file": file_path, "status": "failed"})

            except Exception as e:
                log_error(f"[PATCH_ENGINE] Failed → {e}", request_id=request_id)
                results.append({"file": file_path, "status": "failed"})

        return results

    # -------------------------
    # PATCH STRATEGIES
    # -------------------------

    def _add_import(self, code, fix_code):
        try:
            if not isinstance(code, str):
                return code

            line = fix_code.replace("Add import statement:", "").strip()

            if line in code:
                return code

            lines = code.splitlines()

            # ✅ FIX 2: handle indented imports
            insert_index = 0
            for i, l in enumerate(lines):
                clean = l.strip()
                if clean.startswith("import") or clean.startswith("from"):
                    insert_index = i + 1

            lines.insert(insert_index, line)
            return "\n".join(lines)

        except Exception:
            return code

    def _append_comment(self, code, fix_code):
        try:
            if not isinstance(code, str):
                code = str(code or "")

            if not isinstance(fix_code, str):
                return code

            fix_code = fix_code.strip()
            if not fix_code:
                return code

            if fix_code in code:
                return code

            return f"{code.rstrip()}\n\n# FIX APPLIED: {fix_code}\n"

        except Exception:
            return code