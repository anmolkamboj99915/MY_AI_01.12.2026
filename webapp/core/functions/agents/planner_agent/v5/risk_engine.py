from typing import Dict, Any, List


class RiskEngine:
    """
    Advanced risk analysis system.

    Replaces weak mistake prediction with:
    - risk_score (0–100)
    - categorized risks
    - structured output

    SAFE:
    - no crashes
    - handles partial context
    """

    def __init__(self):
        pass

    # -------------------------
    # PUBLIC API
    # -------------------------

    def analyze(self, context: Dict[str, Any]) -> Dict[str, Any]:
        if not isinstance(context, dict):
            return self._empty()

        goal = str(context.get("goal", "")).lower()
        raw_tasks = context.get("tasks") or []

        if isinstance(raw_tasks, str):
            raw_tasks = [raw_tasks]
        elif not isinstance(raw_tasks, list):
            raw_tasks = list(raw_tasks) if hasattr(raw_tasks, "__iter__") else []

        tasks = []

        for t in raw_tasks:
            if isinstance(t, str):
                t_clean = t.strip().lower()
                if t_clean:
                    tasks.append(t_clean)
        
        raw_features = context.get("features") or []

        if isinstance(raw_features, str):
            raw_features = [raw_features]
        elif not isinstance(raw_features, list):
            raw_features = list(raw_features) if hasattr(raw_features, "__iter__") else []

        features = []
        seen = set()

        alias_map = {
            "ai": "ai_ml",
            "auth": "authentication"
        }

        for f in raw_features:
            if isinstance(f, str):
                f_clean = f.strip().lower()

                if not f_clean:
                    continue

                f_clean = alias_map.get(f_clean, f_clean)

                if f_clean not in seen:
                    seen.add(f_clean)
                    features.append(f_clean)

        risk_types = []

        # individual risk checks
        risk_types += self._check_complexity(tasks, features)
        risk_types += self._check_dependencies(tasks)
        risk_types += self._check_architecture(goal, features)
        risk_types += self._check_execution(tasks)

        # deduplicate
        risk_types = sorted(set(risk_types))

        risk_score = self._compute_score(risk_types, tasks)

        return {
            "risk_score": risk_score,
            "risk_types": risk_types,
            "summary": self._build_summary(risk_score, risk_types)
        }

    # -------------------------
    # RISK CHECKS
    # -------------------------

    def _check_complexity(self, tasks: List[str], features: List[str]) -> List[str]:
        risks = []

        if len(tasks) > 7:
            risks.append("high_task_complexity")

        if len(features) > 5:
            risks.append("feature_overload")

        return risks

    def _check_dependencies(self, tasks: List[str]) -> List[str]:
        risks = []

        text = " ".join(tasks).lower()

        # normalize common aliases
        text = text.replace("db", "database")
        text = text.replace("backend", "api")
        text = text.replace("service", "api")
        text = text.replace("ui", "frontend")

        words = set(text.split())

        if "database" in words and "api" not in words:
            risks.append("missing_api_layer")

        if "frontend" in words and "api" not in words:
            risks.append("frontend_without_backend")

        return risks

    def _check_architecture(self, goal: str, features: List[str]) -> List[str]:
        risks = []

        if ("microservice" in goal or "microservices" in goal) and len(features) < 3:
            risks.append("over_engineering")

        goal_words = set(goal.split())

        has_ai = (
            "ai" in goal_words
            or "ml" in goal_words
            or "machine learning" in goal
            or "deep learning" in goal
            or "ai_ml" in features
        )

        has_data = "data" in goal or "dataset" in goal or "pipeline" in goal

        if has_ai and not has_data:
            risks.append("missing_data_pipeline")

        return risks

    def _check_execution(self, tasks: List[str]) -> List[str]:
        risks = []

        keywords = " ".join(tasks).lower()
        words = set(keywords.split())

        if "deploy" in words and "test" not in words:
            risks.append("deployment_without_testing")

        auth_indicators = {"auth", "authentication", "authorization", "login", "jwt", "oauth"}

        has_auth = any(a in words for a in auth_indicators)

        if has_auth and "security" not in words:
            risks.append("weak_security_design")

        return risks

    # -------------------------
    # SCORING
    # -------------------------

    def _compute_score(self, risk_types: List[str], tasks: List[str]) -> int:
        score = 0

        risk_weight = {
            "high_task_complexity": 25,
            "feature_overload": 20,
            "missing_api_layer": 30,
            "frontend_without_backend": 30,
            "over_engineering": 20,
            "missing_data_pipeline": 35,
            "deployment_without_testing": 25,
            "weak_security_design": 30
        }

        for r in risk_types:
            score += risk_weight.get(r, 10)

        # normalize based on task size
        if len(tasks) < 3:
            score = int(score * 0.7)

        return min(score, 100)

    # -------------------------
    # HELPERS
    # -------------------------

    def _build_summary(self, score: int, risks: List[str]) -> str:
        if score < 20:
            return "low risk"
        elif score < 50:
            return "moderate risk"
        elif score < 80:
            return "high risk"
        return "critical risk"

    def _empty(self):
        return {
            "risk_score": 0,
            "risk_types": [],
            "summary": "no risk detected"
        }