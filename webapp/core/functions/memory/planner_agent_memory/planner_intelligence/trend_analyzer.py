from core.functions.logging.logger import log_info, log_error

from core.functions.memory.planner_agent_memory.planner_intelligence.github_intelligence import get_trending_features


class TrendAnalyzer:
    """
    Trend Analyzer

    Responsible for:
    - Identifying modern best practices
    - Mapping features → trending improvements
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

    def _contains(self, features, keyword):
        return any(keyword in f for f in features)

    def _deduplicate(self, items):
        seen = set()
        result = []

        for item in items:
            clean = item.strip()
            key = clean.lower()

            if not clean or key in seen:
                continue

            seen.add(key)
            result.append(clean)

        return result

    # ---------------------------
    # MAIN ANALYZER
    # ---------------------------

    def analyze(self, features):
        try:
            if not isinstance(features, list):
                return {}

            features = self._normalize(features)

            trends = []

            # ---------------------------
            # LOAD TREND DATA
            # ---------------------------

            try:
                all_trends = get_trending_features()
            except Exception as e:
                log_error(f"[TREND_ANALYZER] Failed to load trends → {e}")
                all_trends = {}

            # ---------------------------
            # MATCH FEATURE → TRENDS (fuzzy)
            # ---------------------------

            for feature in features:
                trends.extend(self._match(feature, all_trends))

            # ---------------------------
            # GENERIC MODERN PRACTICES (smart detection)
            # ---------------------------

            if self._contains(features, "api"):
                trends.extend([
                    "Use async frameworks",
                    "Apply rate limiting",
                    "Use structured validation"
                ])

            if self._contains(features, "frontend"):
                trends.extend([
                    "Use modern state management",
                    "Optimize bundle size",
                    "Apply component-driven design"
                ])

            if self._contains(features, "ai"):
                trends.extend([
                    "Use vector databases",
                    "Implement prompt optimization",
                    "Add feedback learning loops"
                ])

            if self._contains(features, "database"):
                trends.extend([
                    "Use indexing and query optimization",
                    "Consider NoSQL for scalability",
                    "Implement caching layer"
                ])

            # ---------------------------
            # CLEAN & FORMAT
            # ---------------------------

            clean = self._deduplicate(trends)

            if not clean:
                return {}

            result = {
                "trend_insights": clean[:10]
            }

            log_info("[TREND_ANALYZER] Trends analyzed")

            return result

        except Exception as e:
            log_error(f"[TREND_ANALYZER] Failed → {e}")
            return {}