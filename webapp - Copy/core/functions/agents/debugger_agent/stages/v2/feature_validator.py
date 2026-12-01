import ast
from core.functions.logging.logger import log_error


class FeatureValidator:
    """
    Stage-2: Feature-Aware Validation
    """

    def check(self, project_files, features=None, request_id=None):
        results = []

        if not isinstance(project_files, list):
            return results

        if not isinstance(features, (list, tuple, set)):
            features = []

        try:
            features = [
                str(f).lower().strip()
                for f in features
                if isinstance(f, str) and f.strip()
            ]

            feature_set = set(features)  # ✅ FIX

            file_maps = []

            # ---------------- PARSE FILES ----------------
            for item in project_files:
                if not isinstance(item, dict):
                    continue

                file_path = item.get("file")
                code = item.get("code")

                if not isinstance(code, str):
                    continue

                try:
                    tree = ast.parse(code)
                except Exception:
                    continue

                file_maps.append((file_path, code.lower(), tree))

            seen = set()

            # ---------------- AUTH CHECK ----------------
            if "auth" in feature_set:
                found = False

                for file_path, code, tree in file_maps:
                    if any(k in code for k in ["login", "token", "auth", "jwt"]):
                        found = True
                        break

                if not found:
                    key = ("auth",)
                    if key not in seen:
                        seen.add(key)
                        results.append({
                            "type": "feature_error",
                            "file": "project",
                            "message": "Auth feature expected but no login/token/auth logic found",
                            "line": None
                        })

            # ---------------- API CHECK ----------------
            if "api" in feature_set:
                found = False

                for file_path, code, tree in file_maps:

                    for node in ast.walk(tree):
                        if isinstance(node, ast.FunctionDef):
                            for deco in node.decorator_list:

                                # ✅ FIX: support Call + Attribute
                                if isinstance(deco, ast.Attribute):
                                    attr_name = deco.attr
                                elif isinstance(deco, ast.Call) and isinstance(deco.func, ast.Attribute):
                                    attr_name = deco.func.attr
                                else:
                                    continue

                                if attr_name in ("route", "get", "post", "put", "delete"):
                                    found = True
                                    break

                        if found:
                            break

                    if found:
                        break

                if not found:
                    key = ("api",)
                    if key not in seen:
                        seen.add(key)
                        results.append({
                            "type": "feature_error",
                            "file": "project",
                            "message": "API feature expected but no routes/endpoints detected",
                            "line": None
                        })

            # ---------------- DATABASE CHECK ----------------
            if "database" in feature_set or "db" in feature_set:
                found = False

                for file_path, code, tree in file_maps:
                    if any(k in code for k in ["connect", "session", "engine", "cursor", "db"]):
                        found = True
                        break

                if not found:
                    key = ("db",)
                    if key not in seen:
                        seen.add(key)
                        results.append({
                            "type": "feature_error",
                            "file": "project",
                            "message": "Database feature expected but no connection/session logic found",
                            "line": None
                        })

        except Exception as e:
            log_error(f"[FEATURE_VALIDATOR] Failed → {e}", request_id=request_id)

        return results