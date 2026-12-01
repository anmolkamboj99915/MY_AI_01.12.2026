from core.functions.logging.logger import log_info, log_error

from core.functions.memory.planner_agent_memory.planner_intelligence.github_intelligence import (
    get_trending_features,
    get_repo_patterns
)


class GitHubScraper:
    """
    GitHub Intelligence Scraper (lightweight)

    Responsible for:
    - Providing trending features
    - Suggesting repo structure patterns
    """

    def __init__(self):
        pass

    # ---------------------------
    # INTERNAL HELPERS
    # ---------------------------

    def _normalize(self, items):
        return [
            str(i).lower().strip()
            for i in items
            if isinstance(i, (str, int, float)) and str(i).strip()
        ]

    def _match(self, key, source_dict):
        matched = []

        if not isinstance(key, str):
            return matched

        for k, values in source_dict.items():
            if not isinstance(k, str) or not isinstance(values, list):
                continue

            if k in key or key in k:
                matched.extend(values)

        return matched

    def _deduplicate(self, items):
        seen = set()
        result = []

        for item in items:
            if item not in seen:
                seen.add(item)
                result.append(item)

        return result

    # ---------------------------
    # MAIN FETCH
    # ---------------------------

    def fetch(self, features, project_type=None):
        try:
            if not isinstance(features, list):
                features = []

            features = self._normalize(features)

            trends = {}
            patterns = {}

            # ---------------------------
            # LOAD TREND DATA
            # ---------------------------

            try:
                all_trends = get_trending_features()
            except Exception as e:
                log_error(f"[GITHUB_SCRAPER] Failed to load trends → {e}")
                all_trends = {}

            # ---------------------------
            # LOAD PATTERNS
            # ---------------------------

            try:
                repo_patterns = get_repo_patterns()
            except Exception as e:
                log_error(f"[GITHUB_SCRAPER] Failed to load patterns → {e}")
                repo_patterns = {}

            # ---------------------------
            # MATCH BASED ON FEATURES
            # ---------------------------

            for feature in features:
                matched_trends = self._match(feature, all_trends)
                matched_patterns = self._match(feature, repo_patterns)

                if matched_trends:
                    trends.setdefault(feature, []).extend(matched_trends)

                if matched_patterns:
                    patterns.setdefault(feature, []).extend(matched_patterns)

            # ---------------------------
            # PROJECT TYPE BOOST
            # ---------------------------

            if isinstance(project_type, str) and project_type.strip():
                pt = project_type.lower().strip()

                matched_trends = self._match(pt, all_trends)
                matched_patterns = self._match(pt, repo_patterns)

                if matched_trends:
                    trends.setdefault(pt, []).extend(matched_trends)

                if matched_patterns:
                    patterns.setdefault(pt, []).extend(matched_patterns)

            # ---------------------------
            # CLEAN OUTPUT
            # ---------------------------

            for k in trends:
                trends[k] = self._deduplicate(trends[k])[:10]

            for k in patterns:
                patterns[k] = self._deduplicate(patterns[k])[:10]

            result = {}

            if trends:
                result["trending_features"] = trends

            if patterns:
                result["repo_patterns"] = patterns

            if not result:
                return {}

            log_info("[GITHUB_SCRAPER] Intelligence fetched")

            return result

        except Exception as e:
            log_error(f"[GITHUB_SCRAPER] Failed → {e}")
            return {}