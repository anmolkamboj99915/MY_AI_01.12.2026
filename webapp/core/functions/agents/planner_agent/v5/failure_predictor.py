from typing import Dict, Any, List


class FailurePredictor:
    """
    Predicts probability of failure BEFORE execution.

    Outputs:
    {
        "failure_probability": 0–100,
        "failure_types": [...],
        "confidence": "low|medium|high"
    }

    SAFE:
    - no crashes
    - works with partial context
    """

    def __init__(self):
        pass

    def predict(self, context: Dict[str, Any]) -> Dict[str, Any]:
        if not isinstance(context, dict):
            return self._empty()

        goal = str(context.get("goal", "")).lower()

        raw_tasks = context.get("tasks") or []

        if isinstance(raw_tasks, str):
            raw_tasks = [raw_tasks]

        elif not isinstance(raw_tasks, list):
            raw_tasks = list(raw_tasks) if hasattr(raw_tasks, "__iter__") else []

        tasks = self._clean_list(raw_tasks)

        raw_features = context.get("features") or []

        if isinstance(raw_features, str):
            raw_features = [raw_features]

        elif not isinstance(raw_features, list):
            raw_features = list(raw_features) if hasattr(raw_features, "__iter__") else []
            
        features = self._clean_list(raw_features)

        risk_signals = []

        # ---------------------------
        # SIGNAL 1: Task Complexity
        # ---------------------------
        if len(tasks) > 8:
            risk_signals.append("high_task_volume")

        if len(tasks) <= 2:
            risk_signals.append("underdefined_scope")

        # ---------------------------
        # SIGNAL 2: Dependency Gaps
        # ---------------------------
        task_text = " ".join(tasks)

        # normalize for better matching
        task_text = task_text.replace("apis", "api")
        task_text = task_text.replace("authentication", "auth")
        task_text = task_text.replace("testing", "test")
        task_text = task_text.replace("db", "database")
        task_text = task_text.replace("backend", "api")
        task_text = task_text.replace("service", "api")
        task_text = task_text.replace("ui", "frontend")

        api_indicators = {"api", "endpoint", "route", "routes", "rest", "graphql", "server"}     

        for t in tasks:
            t_norm = t.lower()

            # apply SAME normalization as task_text
            t_norm = t_norm.replace("apis", "api")
            t_norm = t_norm.replace("authentication", "auth")
            t_norm = t_norm.replace("testing", "test")
            t_norm = t_norm.replace("db", "database")
            t_norm = t_norm.replace("backend", "api")
            t_norm = t_norm.replace("service", "api")
            t_norm = t_norm.replace("ui", "frontend")
            t_words = set(t_norm.split())
            if "database" in t_words and not any(ind in t_words for ind in api_indicators):
                risk_signals.append("missing_api_layer")

            if "frontend" in t_words and not any(ind in t_words for ind in api_indicators):
                risk_signals.append("frontend_backend_gap")

        # ---------------------------
        # SIGNAL 3: Architecture Risk
        # ---------------------------
        if "microservice" in goal or "microservices" in goal:
            if len(features) < 3:
                risk_signals.append("over_engineered_architecture")

        # ---------------------------
        # SIGNAL 4: AI Risk
        # ---------------------------
        if "ai" in goal or "ai_ml" in features or "ai_ml" in goal:
            if "data" not in goal and "pipeline" not in task_text:
                risk_signals.append("missing_data_pipeline")

        # ---------------------------
        # SIGNAL 5: Execution Risk
        # ---------------------------
        test_indicators = {"test", "tests", "unit", "pytest"}

        task_words = set(task_text.split())

        has_testing = any(ind in task_words for ind in test_indicators)

        if "deploy" in task_words and not has_testing:
            risk_signals.append("deployment_without_testing")

        security_indicators = {"security", "jwt", "oauth", "permissions", "roles"}

        has_security = any(ind in task_words for ind in security_indicators)

        auth_indicators = {"auth", "authorization", "login", "jwt", "oauth"}

        has_auth = any(ind in task_words for ind in auth_indicators)

        if has_auth and not has_security:
            risk_signals.append("weak_security_design")

        # ---------------------------
        # SCORE COMPUTATION
        # ---------------------------
        failure_probability = self._compute_score(risk_signals, tasks)

        return {
            "failure_probability": failure_probability,
            "failure_types": sorted(set(risk_signals)),
            "confidence": self._prediction_confidence(tasks, risk_signals)
        }

    # ---------------------------
    # INTERNAL HELPERS
    # ---------------------------

    def _clean_list(self, items: List[Any]) -> List[str]:
        clean = []
        seen = set()

        alias_map = {
            "ai": "ai_ml",
            "auth": "authentication"
        }

        for i in items:
            if not isinstance(i, str):
                continue

            v = i.strip().lower()
            if not v:
                continue

            v = alias_map.get(v, v)

            if v not in seen:
                seen.add(v)
                clean.append(v)

        return clean

    def _compute_score(self, risks: List[str], tasks: List[str]) -> int:
        score = 0

        weights = {
            "high_task_volume": 25,
            "underdefined_scope": 20,
            "missing_api_layer": 30,
            "frontend_backend_gap": 30,
            "over_engineered_architecture": 20,
            "missing_data_pipeline": 35,
            "deployment_without_testing": 25,
            "weak_security_design": 30
        }

        for r in risks:
            score += weights.get(r, 10)

        # normalize small systems
        if len(tasks) < 3:
            score = int(score * 0.7)

        return max(0, min(score, 100))

    def _prediction_confidence(self, tasks: List[str], risks: List[str]) -> str:
        """
        Confidence = how reliable this prediction is
        NOT how risky the system is
        """

        if len(tasks) < 2:
            return "low"

        if len(tasks) > 6 and len(risks) > 2:
            return "high"

        return "medium"

    def _empty(self) -> Dict[str, Any]:
        return {
            "failure_probability": 0,
            "failure_types": [],
            "confidence": "low"
        }