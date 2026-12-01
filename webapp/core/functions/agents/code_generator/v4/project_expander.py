import os
import copy
from core.functions.logging.logger import log_info, log_error


class ProjectExpander:
    """
    Stage-4 Project Expander

    Purpose:
    - Expand project automatically based on:
        - features
        - feedback
        - evolution signals

    - Adds:
        - new files
        - missing components
        - architectural improvements

    DOES NOT break existing structure
    """

    def __init__(self):
        pass

    # ---------------------------
    # SAFETY HELPERS
    # ---------------------------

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
            key = str(item).lower().strip()
            if key and key not in seen:
                seen.add(key)
                result.append(item)
        return result

    # ---------------------------
    # CORE: DETECT EXPANSION
    # ---------------------------

    def detect_expansion(self, plan):
        """
        Detect what new files should be added
        """
        try:
            plan = self._safe_dict(plan)

            metadata = self._safe_dict(plan.get("metadata"))
            features = self._normalize_lower(metadata.get("features", []))
            files = self._safe_list(plan.get("files"))

            suggestions = []

            def has_file(keyword):
                keyword = keyword.lower()
                return any(
                    keyword in os.path.splitext(os.path.basename(f))[0].lower()
                    for f in files if isinstance(f, str)
                )

            def has_feature(keyword):
                keyword = keyword.lower()
                return any(
                    keyword in f.split("_") or f in keyword
                    for f in features
                    if isinstance(f, str)
                )
                
            # ---------------------------
            # API / BACKEND
            # ---------------------------
            if has_feature("api"):
                if not has_file("routes"):
                    suggestions.append("routes.py")
                if not has_file("controller"):
                    suggestions.append("controllers.py")
                if not has_file("service"):
                    suggestions.append("services.py")

            # ---------------------------
            # DATABASE
            # ---------------------------
            if has_feature("database"):
                if not has_file("model"):
                    suggestions.append("models.py")
                if not has_file("repository"):
                    suggestions.append("repository.py")

            # ---------------------------
            # AUTH
            # ---------------------------
            if has_feature("auth"):
                if not has_file("auth"):
                    suggestions.append("auth.py")

            # ---------------------------
            # LOGGING
            # ---------------------------
            if not has_feature("logging"):
                suggestions.append("logger.py")

            # ---------------------------
            # VALIDATION
            # ---------------------------
            if has_feature("api") and not has_feature("validation"):
                suggestions.append("validators.py")

            # ---------------------------
            # CONFIG
            # ---------------------------
            if not has_feature("config"):
                suggestions.append("config.py")

            # ---------------------------
            # TESTING
            # ---------------------------
            if not has_feature("test"):
                suggestions.append("tests/test_main.py")

            # ---------------------------
            # PERFORMANCE
            # ---------------------------
            if has_feature("cache") and not has_file("cache"):
                suggestions.append("cache.py")

            suggestions = self._deduplicate(suggestions)

            if suggestions:
                log_info(f"[PROJECT_EXPANDER] Expansion detected → {len(suggestions)} files")

            return suggestions[:15]

        except Exception as e:
            log_error(f"[PROJECT_EXPANDER] Detection failed → {e}")
            return []

    # ---------------------------
    # APPLY EXPANSION
    # ---------------------------

    def apply_expansion(self, plan, new_files):
        """
        Safely merge new files into plan
        """
        try:
            plan = copy.deepcopy(self._safe_dict(plan))
            new_files = self._safe_list(new_files)

            existing_files = self._safe_list(plan.get("files"))
            merged = list(existing_files)

            for f in new_files:
                if isinstance(f, str) and f not in merged:
                    merged.append(f)

            plan["files"] = self._deduplicate(merged)

            log_info(f"[PROJECT_EXPANDER] Files expanded → {len(new_files)} added")

            return plan

        except Exception as e:
            log_error(f"[PROJECT_EXPANDER] Apply failed → {e}")
            return plan

    # ---------------------------
    # FEATURE ENHANCEMENT
    # ---------------------------

    def enhance_features(self, plan, new_files):
        """
        Add inferred features based on new files
        """
        try:
            plan = copy.deepcopy(self._safe_dict(plan))
            metadata = self._safe_dict(plan.get("metadata"))

            features = self._normalize_lower(metadata.get("features", []))

            inferred = []

            for f in new_files:
                if not isinstance(f, str):
                    continue

                f_lower = f.lower()

                if "auth" in f_lower:
                    inferred.append("auth")
                elif "model" in f_lower:
                    inferred.append("database")
                elif "route" in f_lower:
                    inferred.append("api")
                elif "test" in f_lower:
                    inferred.append("test")

                elif "cache" in f_lower:
                    inferred.append("cache")
                elif "config" in f_lower:
                    inferred.append("config")

            features.extend(inferred)
            features = self._deduplicate(features)

            metadata["features"] = features
            plan["metadata"] = metadata

            return plan

        except Exception as e:
            log_error(f"[PROJECT_EXPANDER] Feature enhancement failed → {e}")
            return plan

    # ---------------------------
    # FULL PIPELINE
    # ---------------------------

    def process(self, plan):
        """
        Full expansion pipeline:
        detect → apply → enhance
        """
        try:
            plan = copy.deepcopy(self._safe_dict(plan))

            new_files = self.detect_expansion(plan)

            if not new_files:
                return plan

            plan = self.apply_expansion(plan, new_files)
            plan = self.enhance_features(plan, new_files)

            return plan

        except Exception as e:
            log_error(f"[PROJECT_EXPANDER] Process failed → {e}")
            return plan