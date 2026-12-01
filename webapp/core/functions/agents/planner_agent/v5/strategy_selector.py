from typing import Dict, Any, List


class StrategySelector:
    """
    Selects best planning strategy BEFORE LLM execution.

    WHY:
    - Planner should not blindly generate 1 plan
    - Enables architectural intelligence

    OUTPUT:
    {
        "selected": {...},
        "candidates": [...],
    }
    """

    def __init__(self):
        pass

    # -------------------------
    # PUBLIC API
    # -------------------------

    def select(self, context: Dict[str, Any]) -> Dict[str, Any]:
        if not isinstance(context, dict):
            return {"selected": {}, "candidates": []}

        goal = str(context.get("goal", "")).strip().lower()
        goal_tokens = goal.split()
        tasks = context.get("tasks") or []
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

                # 🔥 normalize aliases
                f_clean = alias_map.get(f_clean, f_clean)

                if f_clean not in seen:
                    seen.add(f_clean)
                    features.append(f_clean)

        if not isinstance(tasks, list):
            tasks = []
        if not isinstance(features, list):
            features = []

        candidates = self._generate_candidates(goal, goal_tokens, tasks, features)

        scored = []
        for strategy in candidates:
            score = self._score_strategy(strategy, goal, goal_tokens, tasks, features)

            strategy_copy = dict(strategy)  # 🔥 prevent mutation
            strategy_copy["score"] = score

            scored.append(strategy_copy)

        # select best
        best = max(scored, key=lambda x: x.get("score", 0)) if scored else {}

        return {
            "selected": best,
            "candidates": scored
        }

    # -------------------------
    # STRATEGY GENERATION
    # -------------------------

    def _generate_candidates(
        self,
        goal: str,
        goal_tokens: List[str],
        tasks: List[str],
        features: List[str]
    ) -> List[Dict[str, Any]]:

        candidates = []
        # baseline (always)
        candidates.append({
            "type": "monolith",
            "description": "Single unified system",
        })

        candidates.append({
            "type": "modular",
            "description": "Modular components with separation",
        })

        # condition-based strategies
        if self._is_complex(tasks, features):
            candidates.append({
                "type": "microservices",
                "description": "Distributed services architecture",
            })


        has_ai = (
            "ai" in goal_tokens
            or "ml" in goal_tokens
            or "ai_ml" in features
            or "machine learning" in goal
            or "deep learning" in goal
        )

        if has_ai:
            candidates.append({
                "type": "ai_pipeline",
                "description": "Pipeline-based AI system",
            })

        if "api" in goal_tokens or "backend" in goal_tokens:
            candidates.append({
                "type": "layered_backend",
                "description": "Controller-service-repository layers",
            })

        return candidates

    # -------------------------
    # SCORING
    # -------------------------

    def _score_strategy(
        self,
        strategy: Dict[str, Any],
        goal: str,
        goal_tokens: List[str],
        tasks: List[str],
        features: List[str]
    ) -> int:

        score = 0
        stype = strategy.get("type", "")

        # base safety
        if stype == "monolith":
            score += 40

        if stype == "modular":
            score += 60

        # complexity boost
        if self._is_complex(tasks, features):
            if stype == "microservices":
                score += 80
            elif stype == "modular":
                score += 20
            elif stype == "monolith":
                score -= 10

        # AI systems
        has_ai = (
            "ai" in goal_tokens
            or "ml" in goal_tokens
            or "ai_ml" in features
            or "machine learning" in goal
            or "deep learning" in goal
        )

        if has_ai:
            if stype == "ai_pipeline":
                score += 90

        # backend systems
        if "api" in goal_tokens or "backend" in goal_tokens:
            if stype == "layered_backend":
                score += 70

        # too small system penalty
        if len(tasks) < 3 and stype == "microservices":
            score -= 40

        return score

    # -------------------------
    # HELPERS
    # -------------------------

    def _is_complex(self, tasks: List[str], features: List[str]) -> bool:
        if len(tasks) > 5:
            return True

        complex_keywords = ["scalable", "distributed", "multi", "real-time"]
        text = " ".join([t for t in tasks if isinstance(t, str)]).lower()

        for kw in complex_keywords:
            if kw in text:
                return True

        if len(features) > 4:
            return True

        return False