import copy
from typing import Dict, Any


class PlanFormatter:
    """
    SAFE OUTPUT FORMATTER (Stage 28 support)

    Responsibilities:
    - normalize final plan output
    - ensure required fields exist
    - clean unsafe / invalid data
    - NO logic, NO loops, NO planning decisions

    IMPORTANT:
    - does NOT modify planning logic
    - does NOT create dependencies
    """

    def format(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        if not isinstance(plan, dict):
            return {}

        formatted = copy.deepcopy(plan)

        # -------------------------
        # ENSURE CORE FIELDS
        # -------------------------

        formatted["task_graph"] = self._safe_dict(formatted.get("task_graph"))
        formatted["execution_plan"] = self._safe_dict(formatted.get("execution_plan"))
        formatted["simulation"] = self._safe_dict(formatted.get("simulation"))
        formatted["strategy"] = self._safe_dict(formatted.get("strategy"))
        formatted["risk"] = self._safe_dict(formatted.get("risk"))
        formatted["resources"] = self._safe_dict(formatted.get("resources"))
        formatted["failure"] = self._safe_dict(formatted.get("failure"))

        # -------------------------
        # METADATA SAFETY
        # -------------------------

        metadata = formatted.get("metadata")
        if not isinstance(metadata, dict):
            metadata = {}

        formatted["metadata"] = dict(metadata)

        # -------------------------
        # EXPLANATION SAFETY
        # -------------------------

        explanation = formatted.get("explanation")
        if not isinstance(explanation, dict):
            explanation = {}

        formatted["explanation"] = {
            "why_this_plan": explanation.get("why_this_plan", ""),
            "tradeoffs": explanation.get("tradeoffs", []) if isinstance(explanation.get("tradeoffs"), list) else [],
            "alternatives": explanation.get("alternatives", []) if isinstance(explanation.get("alternatives"), list) else []
        }

        # -------------------------
        # SYSTEM METADATA SAFETY
        # -------------------------

        system_metadata = formatted.get("system_metadata")
        if not isinstance(system_metadata, dict):
            system_metadata = {}

        formatted["system_metadata"] = dict(system_metadata)

        return formatted

    # -------------------------
    # INTERNAL SAFETY HELPERS
    # -------------------------

    def _safe_dict(self, value):
        if not isinstance(value, dict):
            return {}
        return dict(value)