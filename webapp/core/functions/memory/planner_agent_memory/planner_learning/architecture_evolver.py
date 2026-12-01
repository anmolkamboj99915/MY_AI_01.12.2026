from core.functions.logging.logger import log_info, log_error
import copy


class ArchitectureEvolver:

    def __init__(self):
        self.rules = {
            "missing_layers": "Add clear separation: controllers / services / models",
            "no_tests": "Add testing layer (unit/integration tests)",
            "flat_structure": "Introduce modular folder structure",
            "no_config": "Add configuration management",
            "no_logging": "Add centralized logging system"
        }

    # ---------------------------
    # INTERNAL HELPERS
    # ---------------------------

    def _extract_paths(self, items):
        paths = []
        for item in items:
            if isinstance(item, dict):
                val = item.get("path", "")
            else:
                val = item

            if isinstance(val, str) and val.strip():
                paths.append(val.lower().strip())

        return paths

    def _deduplicate(self, items):
        seen = set()
        result = []

        for item in items:
            if item not in seen:
                seen.add(item)
                result.append(item)

        return result

    def _has_layer(self, folders, layer):
        variants = {layer, f"{layer}s"}

        return any(
            any(
                folder == v or folder.endswith(f"/{v}") or f"/{v}/" in folder
                for v in variants
            )
            for folder in folders
        )

    # ---------------------------
    # ANALYZE ARCHITECTURE
    # ---------------------------

    def analyze(self, plan):
        """
        plan → dict (planner output)
        returns → list of issues
        """

        try:
            issues = []

            if not isinstance(plan, dict):
                log_error("[ARCH_EVOLVER] Invalid plan input")
                return issues

            files = plan.get("files", [])
            folders = plan.get("folders", [])

            if not isinstance(files, list):
                files = []

            if not isinstance(folders, list):
                folders = []

            file_paths = self._extract_paths(files)
            folder_paths = self._extract_paths(folders)

            # ---------------- BASIC CHECKS ----------------

            if not folder_paths:
                issues.append("flat_structure")

            if not any("test" in p for p in file_paths):
                issues.append("no_tests")

            if not any("config" in p for p in file_paths):
                issues.append("no_config")

            if not any("log" in p for p in file_paths):
                issues.append("no_logging")

            # ---------------- LAYER CHECK ----------------

            expected_layers = ["controller", "service", "model"]

            if not all(self._has_layer(folder_paths, layer) for layer in expected_layers):
                issues.append("missing_layers")

            issues = self._deduplicate(issues)

            log_info(f"[ARCH_EVOLVER] Issues detected → {issues}")

            return issues

        except Exception as e:
            log_error(f"[ARCH_EVOLVER] Analyze failed → {e}")
            return []

    # ---------------------------
    # SUGGEST IMPROVEMENTS
    # ---------------------------

    def suggest(self, issues):
        """
        issues → list
        returns → list of improvements
        """

        try:
            improvements = []

            for issue in issues:
                suggestion = self.rules.get(issue)
                if suggestion:
                    improvements.append(suggestion)

            return improvements

        except Exception as e:
            log_error(f"[ARCH_EVOLVER] Suggest failed → {e}")
            return []

    # ---------------------------
    # APPLY EVOLUTION TO PLAN
    # ---------------------------

    def evolve(self, plan):
        """
        returns improved plan (non-destructive)
        """

        try:
            if not isinstance(plan, dict):
                log_error("[ARCH_EVOLVER] Invalid plan for evolve")
                return plan

            # ✅ deep copy (critical fix)
            updated_plan = copy.deepcopy(plan)

            issues = self.analyze(updated_plan)
            improvements = self.suggest(issues)

            updated_plan["architecture_feedback"] = {
                "issues": issues,
                "improvements": improvements
            }

            return updated_plan

        except Exception as e:
            log_error(f"[ARCH_EVOLVER] Evolve failed → {e}")
            return plan