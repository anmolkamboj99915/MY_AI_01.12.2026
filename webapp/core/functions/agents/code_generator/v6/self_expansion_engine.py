from core.functions.logging.logger import log_info, log_error

try:
    from ..runtime.enhancement_engine import EnhancementEngine
except Exception:
    EnhancementEngine = None


class SelfExpansionEngine:
    """
    Stage-6 Self Expansion Engine

    Purpose:
    - Expand project intelligently after successful generation
    - Add missing or advanced capabilities

    Uses:
    - EnhancementEngine (existing system)
    - Evolution signals (from Stage-5)

    NEVER:
    - blindly create files
    """

    def __init__(self):
        self.enhancer = EnhancementEngine() if EnhancementEngine else None

    # ---------------------------
    # SAFETY HELPERS
    # ---------------------------

    def _safe_dict(self, data):
        return data if isinstance(data, dict) else {}

    def _safe_list(self, data):
        if isinstance(data, (list, tuple, set)):
            return list(data)
        return []

    def _safe_str(self, value):
        try:
            return str(value or "").strip()
        except Exception:
            return ""

    # ---------------------------
    # MAIN ENTRY
    # ---------------------------

    def expand(self, project, result=None):
        """
        Expand project based on signals
        """

        try:
            project = self._safe_dict(project)
            result = self._safe_dict(result)

            project_name = self._safe_str(project.get("project_name"))

            if not project_name:
                log_error("[EXPANSION] Invalid project")
                return []

            # ---------------------------
            # STEP 1: DETECT ENHANCEMENTS
            # ---------------------------
            enhancements = self._detect(project, result)

            if not enhancements:
                log_info("[EXPANSION] No enhancements detected")
                return []

            # ---------------------------
            # STEP 2: MAP TO FILES
            # ---------------------------
            files = self._map_to_files(enhancements)

            if not files:
                return []

            log_info(f"[EXPANSION] Expanding → {len(files)} files")

            return files

        except Exception as e:
            log_error(f"[EXPANSION] Expansion failed → {e}")
            return []

    # ---------------------------
    # DETECT EXPANSION SIGNALS
    # ---------------------------

    def _detect(self, project, result):
        try:
            enhancements = []

            features = self._safe_list(project.get("features", []))

            # use existing enhancement engine if available
            if self.enhancer and hasattr(self.enhancer, "detect_enhancements"):
                detected = self.enhancer.detect_enhancements(project)
                enhancements.extend(self._safe_list(detected))

            # ---------------------------
            # RESULT-BASED SIGNALS
            # ---------------------------
            score = result.get("score")

            if isinstance(score, (int, float)) and score >= 85:
                enhancements.append("high_quality_expand")

            # ---------------------------
            # FEATURE-BASED SIGNALS
            # ---------------------------
            features_lower = [str(f).lower() for f in features]

            def has(x):
                return any(x in f for f in features_lower)

            if has("api") and not has("validation"):
                enhancements.append("add_validation_layer")

            if has("database") and not has("cache"):
                enhancements.append("add_caching")

            if has("auth") and not has("refresh"):
                enhancements.append("add_token_refresh")

            # deduplicate
            return list(set(enhancements))

        except Exception as e:
            log_error(f"[EXPANSION] Detection failed → {e}")
            return []

    # ---------------------------
    # MAP ENHANCEMENTS → FILES
    # ---------------------------

    def _map_to_files(self, enhancements):
        try:
            if not isinstance(enhancements, list):
                return []

            file_map = {
                "add_validation_layer": ["validators.py"],
                "add_caching": ["cache.py"],
                "add_token_refresh": ["auth_refresh.py"],
                "add_repository_pattern": ["repository.py"],
                "add_logging": ["logger.py"],
                "add_testing": ["tests/test_main.py"],
                "add_config_management": ["config.py"],
                "high_quality_expand": ["services.py"]
            }

            files = []

            for e in enhancements:
                mapped = file_map.get(e)

                if isinstance(mapped, list):
                    files.extend(mapped)

            # deduplicate
            unique = []
            seen = set()

            for f in files:
                clean = self._safe_str(f)
                if clean and clean not in seen:
                    seen.add(clean)
                    unique.append(clean)

            return unique[:10]

        except Exception as e:
            log_error(f"[EXPANSION] Mapping failed → {e}")
            return []