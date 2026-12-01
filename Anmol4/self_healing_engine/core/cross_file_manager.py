from core.logger import log_error


class CrossFileManager:
    """
    PURPOSE:
    - Propagate safe changes across multiple files
    - Prevent inconsistent renames / broken references

    DESIGN:
    - Works on file_map: {path: code}
    - Applies ONLY controlled, minimal changes
    - No blind global replace

    SUPPORTED:
    - rename_variable
    - rename_function

    GUARANTEE:
    - Never raises exception
    - Never rewrites entire file blindly
    """

    def propagate(self, file_map: dict, change: dict, dep_graph=None) -> dict:
        if not file_map or not isinstance(file_map, dict):
            return file_map

        if not change or not isinstance(change, dict):
            return file_map

        try:
            change_type = change.get("type")

            if change_type == "rename_variable":
                return self._rename_variable(file_map, change, dep_graph)

            if change_type == "rename_function":
                return self._rename_function(file_map, change, dep_graph)

            return file_map

        except Exception as e:
            log_error(f"[CROSS_FILE] Propagation failed: {e}")
            return file_map

    # -----------------------------------
    # VARIABLE RENAME (SAFE)
    # -----------------------------------
    def _rename_variable(self, file_map: dict, change: dict, dep_graph=None) -> dict:
        old = change.get("from")
        new = change.get("to")

        if not old or not new:
            return file_map

        updated = {}

        for path, code in file_map.items():
            try:
                if not self._is_relevant(path, code, old, dep_graph):
                    updated[path] = code
                    continue

                lines = code.splitlines()
                new_lines = []

                for line in lines:
                    stripped = line.strip()

                    # ❌ DO NOT modify imports
                    if stripped.startswith("import ") or stripped.startswith("from "):
                        new_lines.append(line)
                        continue

                    new_lines.append(self._safe_replace(line, old, new))

                new_code = "\n".join(new_lines)

                updated[path] = new_code

            except Exception:
                updated[path] = code

        return updated


    def _is_relevant(self, path: str, code: str, old: str, dep_graph) -> bool:
        try:
            if not code or old not in code:
                return False

            # fallback if no graph
            if not dep_graph:
                return True

            meta = dep_graph.get(path) or {}

            imports = meta.get("imports", [])
            from_imports = [i.get("name") for i in meta.get("from_imports", [])]

            functions = meta.get("functions", [])
            classes = meta.get("classes", [])

            return (
                old in imports
                or old in from_imports
                or old in functions
                or old in classes
                or old in code
            )

        except Exception:
            return True
        
    # -----------------------------------
    # FUNCTION RENAME (SAFE)
    # -----------------------------------
    def _rename_function(self, file_map: dict, change: dict, dep_graph=None) -> dict:
        old = change.get("from")
        new = change.get("to")

        if not old or not new:
            return file_map

        updated = {}

        for path, code in file_map.items():
            try:
                if not self._is_relevant(path, code, old, dep_graph):
                    updated[path] = code
                    continue

                lines = code.splitlines()
                new_lines = []

                for line in lines:
                    stripped = line.strip()

                    # ❌ DO NOT modify imports
                    if stripped.startswith("import ") or stripped.startswith("from "):
                        new_lines.append(line)
                        continue

                    new_lines.append(self._safe_replace(line, old, new))

                updated[path] = "\n".join(new_lines)

            except Exception:
                updated[path] = code

        return updated

    # -----------------------------------
    # SAFE TOKEN REPLACEMENT
    # -----------------------------------
    def _safe_replace(self, code: str, old: str, new: str) -> str:
        """
        Replace ONLY full tokens (avoid partial corruption)
        Example:
        - 'data' → won't break 'database'
        """

        try:
            import re

            pattern = r'\b' + re.escape(old) + r'\b'
            return re.sub(pattern, new, code)

        except Exception:
            return code