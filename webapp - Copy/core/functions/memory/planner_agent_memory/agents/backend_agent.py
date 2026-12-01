import re
from core.functions.logging.logger import log_info, log_error


SCALABLE_PATTERN = re.compile(r"(?<![a-z0-9])scalable(?![a-z0-9])", re.IGNORECASE)

BACKEND_PATTERNS = [
    re.compile(rf"(?<![a-z0-9]){re.escape(k)}(?![a-z0-9])", re.IGNORECASE)
    for k in [
        "backend", "api", "server", "database",
        "scalability", "performance", "architecture"
    ]
]

class BackendAgent:
    """
    Backend Specialist Agent

    Responsible for:
    - API design improvements
    - backend architecture suggestions
    - validation, error handling, scalability
    """

    def __init__(self):
        self.name = "backend_agent"

    # ---------------------------
    # INTERNAL HELPERS
    # ---------------------------

    def _extract_features(self, context):
        if not isinstance(context, dict):
            return []

        features = context.get("features", [])
        return features if isinstance(features, list) else []


    def _is_backend_query(self, message_lower):
        return any(p.search(message_lower) for p in BACKEND_PATTERNS)

    # ---------------------------
    # MAIN HANDLER
    # ---------------------------

    def handle(self, message, context=None):
        try:
            if not isinstance(message, str) or not message.strip():
                return None

            message_lower = message.lower()
            features = [f.strip().lower() for f in self._extract_features(context) if isinstance(f, str)]

            insights = set()  # prevent duplicates

            # ---------------------------
            # CORE BACKEND ANALYSIS
            # ---------------------------

            if self._is_backend_query(message_lower):
                insights.update([
                    "Ensure RESTful API design with clear route structure",
                    "Add request validation and schema enforcement",
                    "Implement centralized error handling",
                    "Use service layer to separate business logic"
                ])

            # ---------------------------
            # FEATURE-BASED SUGGESTIONS
            # ---------------------------

            if "api" not in features:
                insights.add("Backend/API layer missing — define endpoints and routing")

            if "database" not in features:
                insights.add("No database detected — add persistent storage design")

            if "authentication" not in features:
                insights.add("Missing authentication — implement JWT or session-based auth")

            if "validation" not in features:
                insights.add("Add input validation layer for security and reliability")

            if "logging" not in features:
                insights.add("Introduce structured logging for debugging and monitoring")

            # ---------------------------
            # PERFORMANCE & SCALING (context-aware)
            # ---------------------------

            if "high_load" in features or SCALABLE_PATTERN.search(message_lower):
                insights.update([
                    "Use caching (Redis) to optimize performance",
                    "Consider async processing for heavy operations",
                    "Add rate limiting for API protection"
                ])

            # ---------------------------
            # FALLBACK
            # ---------------------------

            if not insights:
                insights.add("Backend system needs structure and robustness improvements")

            result = "\n".join(f"- {i}" for i in sorted(insights))

            log_info("[BACKEND_AGENT] Insight generated")

            return result

        except Exception as e:
            log_error(f"[BACKEND_AGENT] Failed → {e}")
            return None