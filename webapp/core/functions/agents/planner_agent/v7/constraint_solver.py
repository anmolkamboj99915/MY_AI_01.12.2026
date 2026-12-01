from typing import Dict, Any


class ConstraintSolver:
    """
    Adapts planning decisions based on constraints.

    Inputs:
    - constraints (user/system)
    - strategy
    - risk
    - resources

    Output:
    - adjusted strategy
    - adjusted execution hints

    SAFE:
    - no crashes
    - partial data tolerant
    """

    def __init__(self):
        pass

    def apply(self, context: Dict[str, Any]) -> Dict[str, Any]:
        if not isinstance(context, dict):
            return {}

        constraints = context.get("constraints") or {}
        strategy = context.get("strategy") or {}
        risk = context.get("risk") or {}
        resources = context.get("resources") or {}

        if not isinstance(constraints, dict):
            constraints = {}

        adjusted_strategy = dict(strategy) if isinstance(strategy, dict) else {}
        adjustments = []
        locked = False

        # ---------------------------
        # CONSTRAINT: LOW BUDGET
        # ---------------------------
        if not locked and adjusted_strategy.get("type") and constraints.get("low_budget") is True:
            if adjusted_strategy.get("type") in ["microservices"]:
                adjusted_strategy = {
                    **adjusted_strategy,
                    "type": "monolith",
                    "description": "Budget-optimized monolith",
                    "adjusted": True
                }
                locked = True
                adjustments.append("microservices → monolith (cost reduction)")

        # ---------------------------
        # CONSTRAINT: FAST DELIVERY
        # ---------------------------
        if not locked and adjusted_strategy.get("type") and constraints.get("fast_delivery") is True:
            if adjusted_strategy.get("type") in ["microservices"]:
                adjusted_strategy = {
                    **adjusted_strategy,
                    "type": "modular",
                    "description": "Faster modular architecture",
                    "adjusted": True
                }
                locked = True
                adjustments.append("microservices → modular (speed optimization)")

        # ---------------------------
        # CONSTRAINT: LOW RISK
        # ---------------------------
        risk_score = 0
        if isinstance(risk, dict):
            risk_score = risk.get("risk_score", 0)
            if not isinstance(risk_score, (int, float)):
                risk_score = 0

        if not locked and adjusted_strategy.get("type") and (constraints.get("low_risk") is True or risk_score >= 70):
            if adjusted_strategy.get("type") in ["microservices", "ai_pipeline"]:
                adjusted_strategy = {
                    **adjusted_strategy,
                    "type": "modular",
                    "description": "Risk-adjusted modular system",
                    "adjusted": True
                }
                locked = True
                adjustments.append("high-risk strategy downgraded")

        # ---------------------------
        # CONSTRAINT: LIMITED RESOURCES
        # ---------------------------
        if not locked and constraints.get("limited_resources") is True and adjusted_strategy.get("type"):
            complexity = ""
            if isinstance(resources, dict):
                complexity = resources.get("complexity", "")

            if complexity in ["high", "very_high"]:
                adjusted_strategy = {
                    **adjusted_strategy,
                    "type": "monolith",
                    "description": "Resource-constrained simplified system",
                    "adjusted": True
                }
                locked = True
                adjustments.append("complexity reduced due to resource limits")

        # ---------------------------
        # CONSTRAINT: SCALABILITY REQUIRED
        # ---------------------------
        if not locked and constraints.get("high_scalability") is True and adjusted_strategy.get("type"):
            if adjusted_strategy.get("type") == "monolith":
                adjusted_strategy = {
                    **adjusted_strategy,
                    "type": "modular",
                    "description": "Scalable modular architecture",
                    "adjusted": True
                }
                locked = True
                adjustments.append("monolith → modular (scalability)")

        # ---------------------------
        # EXECUTION MODE ADJUSTMENTS
        # ---------------------------
        execution_mode = "standard"

        stype = adjusted_strategy.get("type")
        if not isinstance(stype, str):
            stype = ""

        if stype == "microservices":
            execution_mode = "distributed"
        elif stype == "monolith":
            execution_mode = "single_unit"
        elif stype == "modular":
            execution_mode = "layered"
        elif stype == "ai_pipeline":
            execution_mode = "pipeline"

        return {
            "strategy": adjusted_strategy,
            "execution_mode": execution_mode,
            "adjustments": adjustments
        }