from core.functions.logging.logger import log_info, log_error


class EnhancementEngine:
    """
    Enhancement Engine for CodeGenerator
    """

    def __init__(self):
        pass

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

    def detect_enhancements(self, project):
        try:
            if not isinstance(project, dict):
                return []

            raw_features = self._safe_list(project.get("features", []))
            features = self._normalize_lower(raw_features)

            enhancements = []

            # ✅ SAFE + ACCURATE MATCHING
            def has_feature(keyword):
                keyword = str(keyword).lower().strip()
                return any(
                    f == keyword or keyword in f.split() or f in keyword
                    for f in features
                )

            # Backend/API improvements
            if has_feature("api"):
                if not has_feature("validation"):
                    enhancements.append("add_validation_layer")

                if not has_feature("logging"):
                    enhancements.append("add_logging")

                # ✅ FIXED (no regression)
                if not (has_feature("rate") or has_feature("limit")):
                    enhancements.append("add_rate_limiting")

            # Database improvements
            if has_feature("database") or has_feature("db"):
                if not has_feature("repository"):
                    enhancements.append("add_repository_pattern")

                if not has_feature("cache"):
                    enhancements.append("add_caching")

            # Auth improvements
            if has_feature("auth") or has_feature("authentication"):
                if not has_feature("refresh"):
                    enhancements.append("add_token_refresh")

            # AI system improvements
            if has_feature("ai"):
                if not has_feature("feedback"):
                    enhancements.append("add_feedback_loop")

                if not has_feature("memory"):
                    enhancements.append("add_memory_optimization")

            # General improvements
            if not has_feature("test"):
                enhancements.append("add_testing")

            if not has_feature("config"):
                enhancements.append("add_config_management")

            if not has_feature("docker"):
                enhancements.append("add_docker_support")

            enhancements = self._deduplicate(enhancements)

            if not enhancements:
                return []

            log_info(f"[ENHANCEMENT_ENGINE] Enhancements detected → {len(enhancements)}")
            return enhancements[:10]

        except Exception as e:
            log_error(f"[ENHANCEMENT_ENGINE] Detection failed → {e}")
            return []

    def map_to_files(self, enhancements):
        try:
            if not isinstance(enhancements, list):
                return []

            file_map = {
                "add_validation_layer": ["validators.py"],
                "add_logging": ["logger.py"],
                "add_rate_limiting": ["rate_limiter.py"],
                "add_repository_pattern": ["repository.py"],
                "add_caching": ["cache.py"],
                "add_token_refresh": ["auth_refresh.py"],
                "add_feedback_loop": ["feedback.py"],
                "add_memory_optimization": ["memory_optimizer.py"],
                "add_testing": ["tests/test_main.py"],
                "add_config_management": ["config.py"],
                "add_docker_support": ["Dockerfile"]
            }

            files = []

            for e in enhancements:
                if e not in file_map:
                    log_error(f"[ENHANCEMENT_ENGINE] Unknown enhancement → {e}")
                    continue

                mapped = file_map[e]
                if isinstance(mapped, list):
                    files.extend(mapped)

            files = self._deduplicate(files)

            # ✅ KEEP YOUR IMPROVEMENT
            return [f.replace("\\", "/").strip() for f in files][:10]

        except Exception as e:
            log_error(f"[ENHANCEMENT_ENGINE] File mapping failed → {e}")
            return []

    def build_strategy_hint(self, enhancements, project_name=None):
        try:
            if not isinstance(enhancements, list) or not enhancements:
                return ""

            lines = []

            for e in enhancements:
                if not isinstance(e, str):
                    continue

                readable = e.replace("_", " ")
                lines.append(f"- {readable}")

            if not lines:
                return ""

            text = "\n".join(lines[:10])
            project_info = f"\nProject: {project_name}" if project_name else ""

            return f"""
PROJECT ENHANCEMENTS TO INCLUDE (PRIORITIZE WHERE NEEDED):
{text}
{project_info}
""".strip()

        except Exception as e:
            log_error(f"[ENHANCEMENT_ENGINE] Strategy hint failed → {e}")
            return ""