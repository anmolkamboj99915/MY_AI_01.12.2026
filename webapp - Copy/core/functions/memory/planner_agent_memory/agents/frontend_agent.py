from core.functions.logging.logger import log_info, log_error
import re

FRONTEND_PATTERNS = [
    re.compile(rf"(?<![a-z0-9_]){re.escape(k)}(?![a-z0-9_])", re.IGNORECASE)
        for k in [
        "ui", "ux", "frontend",
        "layout", "responsive", "interface"
    ]
]

STATE_PATTERNS = [
    re.compile(rf"(?<![a-z0-9_]){re.escape(k)}(?![a-z0-9_])", re.IGNORECASE)
    for k in ["state_management", "redux", "zustand", "context"]
]

UI_UX_PATTERN = re.compile(r"(?<![a-z0-9_])(ui|ux)(?![a-z0-9_])", re.IGNORECASE)

class FrontendAgent:
    """
    Frontend Specialist Agent

    Responsible for:
    - UI/UX improvements
    - frontend architecture
    - usability and responsiveness
    """

    def __init__(self):
        self.name = "frontend_agent"

    # ---------------------------
    # INTERNAL HELPERS
    # ---------------------------

    def _extract_features(self, context):
        if not isinstance(context, dict):
            return []

        features = context.get("features", [])
        return features if isinstance(features, list) else []

    def _is_frontend_query(self, message_lower):
        return any(p.search(message_lower) for p in FRONTEND_PATTERNS)

    def _has_state_management(self, features):
        for f in features:
            if not isinstance(f, str):
                continue
            for p in STATE_PATTERNS:
                if p.search(f):
                    return True
        return False

    # ---------------------------
    # MAIN HANDLER
    # ---------------------------

    def handle(self, message, context=None):
        try:
            if not isinstance(message, str) or not message.strip():
                return None

            message_lower = message.lower()
            features = [
                f.strip().lower()
                for f in self._extract_features(context)
                if isinstance(f, str)
            ]

            insights = set()  # prevent duplicates

            # ---------------------------
            # UI/UX CORE IMPROVEMENTS
            # ---------------------------

            if self._is_frontend_query(message_lower):
                insights.update([
                    "Ensure responsive design across devices",
                    "Use component-based architecture (React/Vue)",
                    "Maintain consistent UI design system",
                    "Optimize user flows and navigation"
                ])

            # ---------------------------
            # FEATURE-BASED SUGGESTIONS
            # ---------------------------

            if not self._is_frontend_query(message_lower) and not any(UI_UX_PATTERN.search(f) for f in features):
                insights.add("Frontend layer missing — add UI interface")

            if "api" in features:
                insights.add("Integrate frontend with backend APIs using clean service layer")

            if "authentication" in features:
                insights.add("Add login/signup UI with proper session handling")

            if not self._has_state_management(features):
                insights.add("Introduce state management (Redux/Zustand/Context API)")

            # ---------------------------
            # PERFORMANCE & UX (context-aware)
            # ---------------------------

            if "slow" in message_lower or "performance" in message_lower:
                insights.update([
                    "Optimize loading with lazy loading and code splitting",
                    "Improve performance using memoization techniques"
                ])

            if "accessibility" in message_lower or "a11y" in message_lower:
                insights.add("Ensure accessibility (ARIA, keyboard navigation)")

            if "error" in message_lower:
                insights.add("Add error boundaries and fallback UI")

            # ---------------------------
            # FALLBACK
            # ---------------------------

            if not insights:
                insights.add("Frontend can be improved with better UX and structure")

            result = "\n".join(f"- {i}" for i in sorted(insights))

            log_info("[FRONTEND_AGENT] Insight generated")

            return result

        except Exception as e:
            log_error(f"[FRONTEND_AGENT] Failed → {e}")
            return None