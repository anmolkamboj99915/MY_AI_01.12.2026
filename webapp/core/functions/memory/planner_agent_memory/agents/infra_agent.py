from core.functions.logging.logger import log_info, log_error
import re

INFRA_PATTERNS = [
    re.compile(rf"(?<![a-z0-9_]){re.escape(k)}(?![a-z0-9_])", re.IGNORECASE)
    for k in [
        "infra", "devops", "deployment", "scalability",
        "docker", "kubernetes", "server", "production"
    ]
]

MONITORING_PATTERNS = [
    re.compile(rf"(?<![a-z0-9_]){re.escape(k)}(?![a-z0-9_])", re.IGNORECASE)
    for k in ["monitoring", "prometheus", "grafana"]
]

LOGGING_PATTERNS = [
    re.compile(rf"(?<![a-z0-9_]){re.escape(k)}(?![a-z0-9_])", re.IGNORECASE)
    for k in ["logging", "logs", "logger"]
]

DOCKER_PATTERNS = [
    re.compile(r"(?<![a-z0-9_])docker(?![a-z0-9_])", re.IGNORECASE)
]

CICD_PATTERNS = [
    re.compile(rf"(?<![a-z0-9_]){k}(?![a-z0-9_])", re.IGNORECASE)
    for k in [
        r"ci_cd",
        r"ci[/_-]?cd",
        r"pipeline",
        r"continuous_integration",
        r"continuous_deployment"
    ]
]

class InfraAgent:
    """
    Infrastructure / DevOps Specialist Agent

    Responsible for:
    - scalability planning
    - deployment strategy
    - CI/CD, monitoring, reliability
    """

    def __init__(self):
        self.name = "infra_agent"

    # ---------------------------
    # INTERNAL HELPERS
    # ---------------------------

    def _extract_features(self, context):
        if not isinstance(context, dict):
            return []

        features = context.get("features", [])
        return features if isinstance(features, list) else []

    def _is_infra_query(self, message_lower):
        return any(p.search(message_lower) for p in INFRA_PATTERNS)

    def _has_monitoring(self, features):
        normalized = [str(f).lower() for f in features]
        return any(
            p.search(f)
            for f in normalized
            for p in MONITORING_PATTERNS
        )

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
            # INFRA CORE SUGGESTIONS
            # ---------------------------

            if self._is_infra_query(message_lower):
                insights.update([
                    "Containerize application using Docker",
                    "Use environment-based configuration (.env)",
                    "Implement horizontal scaling strategy",
                    "Use reverse proxy (NGINX) for load balancing"
                ])

            # ---------------------------
            # FEATURE-BASED SUGGESTIONS
            # ---------------------------

            if not any(
                p.search(f)
                for f in features
                for p in DOCKER_PATTERNS
            ):
                insights.add("Add Docker for consistent deployment")

            if not any(
                p.search(f)
                for f in features
                for p in CICD_PATTERNS
            ):
                insights.add("Set up CI/CD pipeline (GitHub Actions / GitLab CI)")
                
            if not any(
                p.search(f)
                for f in features
                for p in LOGGING_PATTERNS
            ):
                insights.add("Implement centralized logging (ELK / structured logs)")

            if not self._has_monitoring(features):
                insights.add("Add monitoring (Prometheus, Grafana, or similar tools)")

            # ---------------------------
            # RELIABILITY & SECURITY (context-aware)
            # ---------------------------

            if "failure" in message_lower or "reliability" in message_lower:
                insights.update([
                    "Add health check endpoints",
                    "Implement retry mechanisms for failures"
                ])

            if "security" in message_lower or "production" in message_lower:
                insights.update([
                    "Use secrets management for sensitive data",
                    "Enable HTTPS and security headers"
                ])

            # ---------------------------
            # FALLBACK
            # ---------------------------

            if not insights:
                insights.add("Infrastructure layer needs scalability and deployment improvements")

            result = "\n".join(f"- {i}" for i in sorted(insights))

            log_info("[INFRA_AGENT] Insight generated")

            return result

        except Exception as e:
            log_error(f"[INFRA_AGENT] Failed → {e}")
            return None