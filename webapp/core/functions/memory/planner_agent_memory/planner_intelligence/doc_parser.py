from core.functions.logging.logger import log_info, log_error


class DocParser:
    """
    Documentation Intelligence Parser

    Responsible for:
    - Extracting best practices from known tech stacks
    - Providing structured documentation insights
    """

    def __init__(self):
        self.knowledge_base = {
            "fastapi": [
                "Use Pydantic schemas for validation",
                "Leverage dependency injection system",
                "Use async endpoints for performance"
            ],
            "django": [
                "Use Django ORM efficiently",
                "Leverage built-in admin panel",
                "Follow app-based modular structure"
            ],
            "react": [
                "Use hooks for state and lifecycle",
                "Keep components small and reusable",
                "Use proper state management strategy"
            ],
            "database": [
                "Normalize schema design",
                "Use indexing for performance",
                "Avoid N+1 query problems"
            ],
            "api": [
                "Follow RESTful conventions",
                "Use proper status codes",
                "Validate all inputs"
            ]
        }

    # ---------------------------
    # INTERNAL HELPERS
    # ---------------------------

    def _normalize_features(self, features):
        return [
            str(f).lower().strip()
            for f in features
            if isinstance(f, (str, int, float)) and str(f).strip()
        ]

    def _match_knowledge(self, feature):
        matched = []

        for key, values in self.knowledge_base.items():
            if key == feature or key in feature.split():
                matched.extend(values)

        return matched

    def _deduplicate_preserve_order(self, items):
        seen = set()
        result = []

        for item in items:
            if item not in seen:
                seen.add(item)
                result.append(item)

        return result

    # ---------------------------
    # MAIN PARSER
    # ---------------------------

    def parse(self, features, project_type=None):
        try:
            if not isinstance(features, list):
                log_error("[DOC_PARSER] Invalid features input")
                return {}

            features = self._normalize_features(features)
            features = list(dict.fromkeys(features))

            insights = []

            # ---------------------------
            # FEATURE-BASED EXTRACTION
            # ---------------------------

            for feature in features:
                insights.extend(self._match_knowledge(feature))

            # ---------------------------
            # PROJECT TYPE CONTEXT
            # ---------------------------

            if isinstance(project_type, str) and project_type.strip():
                pt = project_type.lower().strip()
                insights.extend(self._match_knowledge(pt))

            # ---------------------------
            # CLEAN & FORMAT
            # ---------------------------

            insights = self._deduplicate_preserve_order(insights)

            if not insights:
                return {}

            result = {
                "documentation_insights": insights[:10]
            }

            log_info("[DOC_PARSER] Insights extracted")

            return result

        except Exception as e:
            log_error(f"[DOC_PARSER] Failed → {e}")
            return {}