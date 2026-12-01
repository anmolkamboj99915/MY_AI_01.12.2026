from core.functions.logging.logger import log_info, log_error

try:
    from core.functions.memory.planner_agent_memory.planner_memory.project_registry import load_registry
except Exception:
    def load_registry():
        return []


class GoalEngine:
    """
    Stage-6 Goal Engine

    Purpose:
    - Decide WHAT system should do next

    Goal Types:
    - generate_missing_files
    - improve_structure
    - expand_features
    - refactor_project

    NO randomness → only signal-based decisions
    """

    def __init__(self):
        self._last_goals = []

    # ---------------------------
    # SAFETY HELPERS
    # ---------------------------

    def _safe_list(self, data):
        if isinstance(data, (list, tuple, set)):
            return list(data)
        return []

    def _safe_dict(self, data):
        return data if isinstance(data, dict) else {}

    def _safe_str(self, value):
        try:
            return str(value or "").strip()
        except Exception:
            return ""

    # ---------------------------
    # MAIN ENTRY
    # ---------------------------

    def get_goals(self):
        """
        Generate list of goals for system
        """

        try:
            projects = load_registry()

            if not isinstance(projects, list) or not projects:
                log_info("[GOAL_ENGINE] No projects found")
                return []

            goals = []

            for project in projects[:5]:
                try:
                    goals.extend(self._analyze_project(project))
                except Exception as e:
                    log_error(f"[GOAL_ENGINE] Project analysis failed → {e}")

            # deduplicate
            goals = self._deduplicate(goals)

            self._last_goals = goals

            log_info(f"[GOAL_ENGINE] Goals generated → {len(goals)}")

            return goals

        except Exception as e:
            log_error(f"[GOAL_ENGINE] Goal generation failed → {e}")
            return []

    # ---------------------------
    # PROJECT ANALYSIS
    # ---------------------------

    def _analyze_project(self, project):
        goals = []

        project = self._safe_dict(project)

        project_name = self._safe_str(project.get("project_name"))
        features = self._safe_list(project.get("features"))
        files = self._safe_list(project.get("files"))

        if not project_name:
            return []

        # ---------------------------
        # 1. MISSING CORE FILES
        # ---------------------------
        missing = self._detect_missing_files(features, files)

        if missing:
            goals.append({
                "type": "generate_missing_files",
                "project": project,
                "files": missing,
                "priority": "high"
            })

        # ---------------------------
        # 2. LOW QUALITY / WEAK PROJECT
        # ---------------------------
        if len(files) < 3:
            goals.append({
                "type": "improve_structure",  # keep unchanged for system compatibility
                "project": project,
                "reason": "underdeveloped_project",
                "priority": "high"
            })

        # ---------------------------
        # 3. FEATURE EXPANSION
        # ---------------------------
        expansion = self._safe_list(self._detect_expansion_opportunities(features))


        if expansion:
            goals.append({
                "type": "expand_features",
                "project": project,
                "features": expansion,
                "priority": "medium"
            })

        # ---------------------------
        # 4. REFACTOR SIGNAL
        # ---------------------------
        if len(files) > 25:
            goals.append({
                "type": "refactor_project",
                "project": project,
                "reason": "large_project",
                "priority": "low"
            })

        return goals

    # ---------------------------
    # DETECT MISSING FILES
    # ---------------------------

    def _detect_missing_files(self, features, files):
        features = [str(f).lower() for f in features if isinstance(f, str)]
        files = [str(f).lower() for f in files if isinstance(f, str)]

        expected = []

        if any(k in features for k in ["api", "backend"]):
            if not any("route" in f for f in files):
                expected.append("routes.py")

        if any(k in features for k in ["database", "db"]):
            if not any("model" in f for f in files):
                expected.append("models.py")

        if any(k in features for k in ["auth", "authentication"]):
            if not any("auth" in f for f in files):
                expected.append("auth.py")

        return expected

    # ---------------------------
    # EXPANSION DETECTION
    # ---------------------------

    def _detect_expansion_opportunities(self, features):
        features = [str(f).lower() for f in features if isinstance(f, str)]

        expansion = []

        def has(f):
            return any(f in x for x in features)

        if has("api") and not has("validation"):
            expansion.append("add_validation")

        if has("database") and not has("cache"):
            expansion.append("add_caching")

        if has("auth") and not has("refresh"):
            expansion.append("add_token_refresh")

        if not has("test"):
            expansion.append("add_testing")

        if not has("config"):
            expansion.append("add_config")

        return expansion

    # ---------------------------
    # DEDUPLICATION
    # ---------------------------

    def _deduplicate(self, goals):
        seen = set()
        result = []

        for g in goals:
            if not isinstance(g, dict):
                continue

            key = (
                self._safe_str(g.get("type")),
                self._safe_str(g.get("project", {}).get("project_name"))
            )

            if key not in seen:
                seen.add(key)
                result.append(g)

        return result

    # ---------------------------
    # DEBUG / INSIGHT
    # ---------------------------

    def get_last_goals(self):
        return self._safe_list(self._last_goals)