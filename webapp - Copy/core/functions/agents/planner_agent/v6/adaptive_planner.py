import copy
from typing import Dict, Any


class AdaptivePlanner:
    """
    Prepares and adapts planning context BEFORE execution.

    Responsibilities:
    - unify context
    - inject strategy decisions
    - attach risk + resource awareness
    - ensure stable input to refinement loop

    IMPORTANT:
    - does NOT create loops
    - does NOT call LLM
    - only shapes data
    """

    def __init__(self):
        pass

    # -------------------------
    # PUBLIC API
    # -------------------------

    def prepare(
        self,
        goal: str,
        tasks,
        task_graph,
        execution_plan,
        strategy_data: Dict[str, Any],
        risk_data: Dict[str, Any],
        resource_data: Dict[str, Any],
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Returns unified planning context
        """

        safe_context = context if isinstance(context, dict) else {}

        prepared = {
            "goal": self._safe_text(goal),
            "tasks": self._safe_list(tasks),
            "features": self._safe_list(safe_context.get("features")),
            "type": self._safe_text(safe_context.get("type")) or "goal",

            # structured system inputs
            "task_graph": self._safe_graph(task_graph),
            "execution_plan": self._safe_execution(execution_plan),

            # intelligence layers
            "strategy": (
                strategy_data.get("selected")
                if isinstance(strategy_data, dict) and isinstance(strategy_data.get("selected"), dict)
                else {}
            ),
            "risk": risk_data if isinstance(risk_data, dict) else {},
            "resources": resource_data if isinstance(resource_data, dict) else {},

            # raw metadata passthrough
            "metadata": {
                "strategy_candidates": (
                    strategy_data.get("candidates", [])
                    if isinstance(strategy_data, dict) and isinstance(strategy_data.get("candidates"), list)
                    else []
                ),
            }
        }
        
        # -------------------------
        # APPLY STRATEGY (NEW)
        # -------------------------
        try:
            strategy = prepared.get("strategy", {})
            strategy_type = strategy.get("type")
            if not isinstance(strategy_type, str):
                strategy_type = ""

            if strategy_type == "microservices":
                prepared["execution_mode"] = "distributed"

            elif strategy_type == "monolith":
                prepared["execution_mode"] = "single_unit"

            elif strategy_type == "modular":
                prepared["execution_mode"] = "layered_modules"

            elif strategy_type == "ai_pipeline":
                prepared["execution_mode"] = "pipeline"

                if isinstance(prepared.get("tasks"), list):
                    task_list = prepared["tasks"]

                    priority_order = [
                        "collect", "load", "ingest",
                        "clean", "preprocess",
                        "train",
                        "evaluate", "test",
                        "deploy"
                    ]

                    def task_priority(task):
                        if not isinstance(task, str):
                            return len(priority_order)
                        t = task
                        for i, keyword in enumerate(priority_order):
                            if keyword in t:
                                return i
                        return len(priority_order)

                    prepared["tasks"] = sorted(task_list, key=task_priority)

            elif strategy_type == "layered_backend":
                prepared["execution_mode"] = "layered_backend"

        except Exception:
            pass

        # -------------------------
        # STRUCTURAL STRATEGY EFFECT (NEW)
        # -------------------------
        try:
            mode = prepared.get("execution_mode")
            mode = mode if isinstance(mode, str) and mode.strip() else "standard"
            prepared["execution_mode"] = mode

            # inject into metadata so downstream engines can use it
            if "metadata" not in prepared:
                prepared["metadata"] = {}

            prepared["metadata"]["execution_mode"] = mode

            if isinstance(prepared.get("execution_plan"), dict):
                prepared["execution_plan"] = copy.deepcopy(prepared["execution_plan"])
                prepared["execution_plan"]["mode"] = mode
                
            # -------------------------
            # GRAPH MODE INJECTION (NEW)
            # -------------------------
            try:
                if isinstance(prepared.get("task_graph"), dict):
                    prepared["task_graph"] = copy.deepcopy(prepared["task_graph"])
                    prepared["task_graph"]["mode"] = mode
                    prepared["task_graph"]["execution_mode"] = mode
    
            except Exception:
                pass

        except Exception:
            pass

        return prepared

    # -------------------------
    # HELPERS
    # -------------------------

    def _safe_text(self, value):
        if not isinstance(value, str):
            return ""
        return value.strip()[:500]

    def _safe_list(self, value):
        if not isinstance(value, list):
            return []

        clean = []
        seen = set()

        alias_map = {
            "ai": "ai_ml",
            "auth": "authentication"
        }

        for v in value:
            if not isinstance(v, str):
                continue

            v_clean = v.strip().lower()

            if not v_clean:
                continue

            # 🔥 normalize aliases (CRITICAL)
            v_clean = alias_map.get(v_clean, v_clean)

            if v_clean not in seen:
                seen.add(v_clean)
                clean.append(v_clean)

        return clean

    def _safe_graph(self, graph):
        try:
            if hasattr(graph, "to_dict"):
                return graph.to_dict()
            if isinstance(graph, dict):
                return copy.deepcopy(graph)
        except Exception:
            pass
        return {}

    def _safe_execution(self, execution_plan):
        try:
            if hasattr(execution_plan, "to_dict"):
                return execution_plan.to_dict()
            if isinstance(execution_plan, dict):
                return copy.deepcopy(execution_plan)
        except Exception:
            pass
        return {}