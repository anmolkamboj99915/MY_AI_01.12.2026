from core.functions.logging.logger import log_info, log_error


class RefactorEngine:
    """
    Refactor Engine for CodeGenerator
    """

    def __init__(self):
        pass

    def _safe_dict(self, data):
        return data if isinstance(data, dict) else {}

    def _safe_list(self, data):
        if isinstance(data, (list, tuple, set)):
            return list(data)
        return []

    def _normalize_lower(self, items):
        return [
            str(i).lower().strip()
            for i in items
            if isinstance(i, str) and i.strip()
        ]

    def _deduplicate(self, items):
        seen = set()
        result = []

        for item in items:
            key = str(item).lower().strip()  # ✅ FIXED
            if key not in seen:
                seen.add(key)
                result.append(item)

        return result

    def analyze(self, project_context):
        try:
            context = self._safe_dict(project_context)

            files = self._safe_list(context.get("files"))
            features = self._normalize_lower(context.get("features", []))
            file_names = [str(f).lower() for f in files if isinstance(f, str)]

            issues = []

            # ✅ SAFE FEATURE MATCHING
            def has_feature(keyword):
                keyword = keyword.lower().strip()
                return any(keyword in f for f in features)

            # --- STRUCTURE ---
            if not file_names:
                issues.append("empty_project_structure")

            if len(file_names) > 30:
                issues.append("large_flat_structure")

            if len(file_names) < 3:
                issues.append("underdeveloped_structure")

            # --- FEATURE / ARCH ---
            if any("api" in f for f in features):
                if not any("service" in f for f in file_names):
                    issues.append("missing_service_layer")

            if any(k in features for k in ["database", "db"]):
                if not any(
                    keyword in fname
                    for fname in file_names
                    for keyword in ["model", "schema"]
                ):
                    issues.append("missing_models")

            if not has_feature("log"):
                issues.append("missing_logging")

            if not has_feature("test"):
                issues.append("missing_tests")

            if not has_feature("config"):
                issues.append("missing_config")

            # --- CODE QUALITY ---
            for f in file_names:
                if "utils" in f and f.count("_") > 3:
                    issues.append("overloaded_utils_file")

                if len(f) > 80:
                    issues.append("long_file_name")

            issues = self._deduplicate(issues)

            if not issues:
                return []

            log_info(f"[REFACTOR_ENGINE] Issues detected → {len(issues)}")
            return issues[:10]

        except Exception as e:
            log_error(f"[REFACTOR_ENGINE] Analyze failed → {e}")
            return []

    def suggest(self, issues):
        try:
            if not isinstance(issues, list) or not issues:
                return []

            suggestions_map = {
                "empty_project_structure": "Define clear modular project structure",
                "large_flat_structure": "Split project into modules (services, models, routes)",
                "underdeveloped_structure": "Expand project with core components",
                "missing_service_layer": "Add service layer for business logic separation",
                "missing_models": "Add models or schema definitions",
                "missing_logging": "Introduce structured logging",
                "missing_tests": "Add unit and integration tests",
                "missing_config": "Introduce config/env management",
                "overloaded_utils_file": "Split utils into smaller modules",
                "long_file_name": "Use concise and meaningful file names"
            }

            suggestions = []

            for issue in issues:
                if issue in suggestions_map:
                    suggestions.append(suggestions_map[issue])
                else:
                    suggestions.append(f"Improve: {issue.replace('_', ' ')}")

            suggestions = self._deduplicate(suggestions)

            return suggestions[:10]

        except Exception as e:
            log_error(f"[REFACTOR_ENGINE] Suggest failed → {e}")
            return []

    def build_refactor_block(self, suggestions, project_name=None):
        try:
            if not isinstance(suggestions, list) or not suggestions:
                return ""

            clean = [
                s.strip() for s in suggestions
                if isinstance(s, str) and s.strip()
            ]

            if not clean:
                return ""

            text = "\n".join(f"- {s}" for s in clean[:10])
            project_info = f"\nProject: {project_name}" if project_name else ""

            return f"""
REFACTORING IMPROVEMENTS (APPLY WHERE NEEDED):
{text}
{project_info}
""".strip()

        except Exception as e:
            log_error(f"[REFACTOR_ENGINE] Block build failed → {e}")
            return ""
        