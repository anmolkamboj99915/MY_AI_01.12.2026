import re
from core.functions.logging.logger import log_info, log_error


class AIAgent:
    """
    AI Specialist Agent

    Responsible for:
    - AI feature suggestions
    - LLM enhancements
    - automation opportunities
    """

    def __init__(self):
        self.name = "ai_agent"

    # ---------------------------
    # INTERNAL HELPERS
    # ---------------------------

    def _extract_features(self, context):
        if not isinstance(context, dict):
            return []

        features = context.get("features", [])
        return features if isinstance(features, list) else []

    def _is_ai_query(self, message_lower):
        keywords = ["ai", "ml", "machine learning", "automation", "intelligence", "enhancement"]

        words = set(re.findall(r'\b\w+\b', message_lower))
        return any(
            (k in words) if " " not in k else re.search(rf"\b{k}\b", message_lower)
            for k in keywords
        )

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
            # AI FEATURE SUGGESTIONS
            # ---------------------------

            if self._is_ai_query(message_lower):
                insights.update([
                    "Add LLM-based automation for decision making",
                    "Introduce agent-based modular AI architecture",
                    "Use embeddings for semantic search or memory",
                    "Add prompt optimization and feedback loops"
                ])

            # ---------------------------
            # CONTEXT-BASED INTELLIGENCE
            # ---------------------------

            if "ai_ml" not in features:
                insights.add("AI/ML capabilities are missing — consider adding intelligent modules")

            if "api" in features:
                insights.add("Add AI-powered API features (recommendations, predictions)")

            if "database" in features:
                insights.add("Use AI for data insights or anomaly detection")

            # ---------------------------
            # FALLBACK
            # ---------------------------

            if not insights:
                insights.add("AI system looks minimal — explore automation and intelligence layers")

            result = "\n".join(f"- {i}" for i in sorted(insights))

            log_info("[AI_AGENT] Insight generated")

            return result

        except Exception as e:
            log_error(f"[AI_AGENT] Failed → {e}")
            return None