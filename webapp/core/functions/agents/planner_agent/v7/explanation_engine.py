from typing import Dict, Any, List


class ExplanationEngine:
    """
    Generates explainable reasoning for the final plan.

    Output:
    {
        "why_this_plan": "...",
        "tradeoffs": [...],
        "alternatives": [...]
    }

    SAFE:
    - deterministic
    - no LLM calls
    - handles partial data
    """

    def __init__(self):
        pass

    def explain(self, context: Dict[str, Any]) -> Dict[str, Any]:
        if not isinstance(context, dict):
            return self._empty()

        strategy = context.get("strategy") or {}
        risk = context.get("risk") or {}
        resources = context.get("resources") or {}

        strategy_type = strategy.get("type")
        if not isinstance(strategy_type, str) or not strategy_type.strip():
            strategy_type = "unknown"
        else:
            strategy_type = strategy_type.strip().lower()

        why = self._build_reason(strategy_type, risk, resources)
        tradeoffs = self._build_tradeoffs(strategy_type)
        alternatives = self._build_alternatives(strategy_type)

        return {
            "why_this_plan": why,
            "tradeoffs": tradeoffs,
            "alternatives": alternatives
        }

    # ---------------------------
    # WHY THIS PLAN
    # ---------------------------
    def _build_reason(self, strategy_type: str, risk: Dict[str, Any], resources: Dict[str, Any]) -> str:
        risk_score = 0
        if isinstance(risk, dict):
            risk_score = risk.get("risk_score", 0)
            if not isinstance(risk_score, (int, float)):
                risk_score = 0

        complexity = ""
        if isinstance(resources, dict):
            complexity = resources.get("complexity", "")

        reasons = []

        if strategy_type == "monolith":
            reasons.append("chosen for simplicity and faster implementation")

        elif strategy_type == "modular":
            reasons.append("chosen for balance between scalability and maintainability")

        elif strategy_type == "microservices":
            reasons.append("chosen for high scalability and distributed architecture")

        elif strategy_type == "ai_pipeline":
            reasons.append("chosen for structured AI workflow and data processing")

        elif strategy_type == "layered_backend":
            reasons.append("chosen for clear backend separation of concerns")

        if risk_score >= 70:
            reasons.append("adjusted due to high risk conditions")

        if complexity in ["high", "very_high"]:
            reasons.append("adapted to handle system complexity")

        if not reasons:
            reasons.append("default planning strategy applied")

        return ". ".join(reasons).capitalize() + "."

    # ---------------------------
    # TRADEOFFS
    # ---------------------------
    def _build_tradeoffs(self, strategy_type: str) -> List[str]:
        mapping = {
            "monolith": [
                "low scalability",
                "tight coupling of components"
            ],
            "modular": [
                "moderate complexity",
                "requires good module design"
            ],
            "microservices": [
                "high operational complexity",
                "deployment overhead"
            ],
            "ai_pipeline": [
                "requires data pipeline setup",
                "higher initial complexity"
            ],
            "layered_backend": [
                "more boilerplate code",
                "slower initial development"
            ]
        }

        return mapping.get(strategy_type, ["no major tradeoffs identified"])

    # ---------------------------
    # ALTERNATIVES
    # ---------------------------
    def _build_alternatives(self, strategy_type: str) -> List[Dict[str, str]]:
        alternatives = []

        all_types = [
            "monolith",
            "modular",
            "microservices",
            "ai_pipeline",
            "layered_backend"
        ]

        for st in all_types:
            if st == strategy_type:
                continue

            alternatives.append({
                "type": st,
                "reason": self._alt_reason(st)
            })

        return alternatives[:3]  # limit output

    def _alt_reason(self, strategy_type: str) -> str:
        reasons = {
            "monolith": "simpler system with faster setup",
            "modular": "better maintainability and separation",
            "microservices": "higher scalability and independence",
            "ai_pipeline": "optimized for AI workflows",
            "layered_backend": "clean backend architecture"
        }
        return reasons.get(strategy_type, "alternative approach")

    # ---------------------------
    # FALLBACK
    # ---------------------------
    def _empty(self) -> Dict[str, Any]:
        return {
            "why_this_plan": "",
            "tradeoffs": [],
            "alternatives": []
        }