from typing import Dict, Any, List


class ContextBuilder:
    """
    CENTRAL INPUT NORMALIZATION LAYER (Stage 30)

    Responsibilities:
    - unify all incoming data into ONE consistent structure
    - remove ambiguity between goal / tasks / context
    - guarantee safe defaults
    - prevent upstream inconsistencies from breaking planner

    IMPORTANT:
    - NO LLM calls
    - NO graph logic
    - NO execution logic
    - PURE normalization layer
    """

    def __init__(self):
        pass

    def build(
        self,
        user_input: Any,
        goal_data: Dict[str, Any],
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Final unified context used by orchestration engine
        """

        safe_context = context if isinstance(context, dict) else {}

        goals = self._extract_goals(user_input, goal_data)

        return {
            "goals": goals,
            "features": self._safe_list(safe_context.get("features")),
            "constraints": self._safe_dict(safe_context.get("constraints")),
            "type": self._safe_text(safe_context.get("type")) or "goal",
            "metadata": {
                "source": "context_builder"
            }
        }

    # -----------------------------
    # GOAL HANDLING
    # -----------------------------

    def _extract_goals(
        self,
        user_input: Any,
        goal_data: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Ensures:
        - always returns list of goals
        - each goal has:
            { goal, tasks, depends_on }
        """

        goals = []

        if isinstance(goal_data, dict):
            if goal_data.get("multi_goal") and isinstance(goal_data.get("goals"), list):
                raw_goals = goal_data.get("goals")
            else:
                raw_goals = [goal_data]
        else:
            raw_goals = []

        if not raw_goals:
            raw_goals = [{
                "goal": self._safe_text(user_input)
            }]

        for g in raw_goals:
            if not isinstance(g, dict):
                continue

            title = g.get("goal") or g.get("title") or self._safe_text(user_input)
            title = self._safe_text(title).lower()

            tasks = g.get("tasks") or []
            tasks = self._safe_tasks(tasks, title)

            depends_on = g.get("depends_on") or []

            if isinstance(depends_on, str):
                depends_on = [depends_on]
            elif isinstance(depends_on, list):
                pass
            else:
                depends_on = []

            depends_on = [d.strip().lower() for d in depends_on if isinstance(d, str) and d.strip()]

            goals.append({
                "goal": title,
                "tasks": tasks,
                "depends_on": depends_on
            })

        return goals

    # -----------------------------
    # SAFETY HELPERS
    # -----------------------------

    def _safe_text(self, value: Any) -> str:
        if not isinstance(value, str):
            value = str(value or "")
        return value.strip()[:500]

    def _safe_list(self, value: Any) -> List[str]:
        if not isinstance(value, list):
            return []

        clean = []
        seen = set()

        for v in value:
            if not isinstance(v, str):
                continue

            v_clean = v.strip()
            key = v_clean.lower()

            if v_clean and key not in seen:
                seen.add(key)
                clean.append(v_clean)

        return clean

    def _safe_dict(self, value: Any) -> Dict[str, Any]:
        return value if isinstance(value, dict) else {}

    def _safe_tasks(self, tasks: Any, fallback: str) -> List[str]:
        """
        Guarantees:
        - tasks always list[str]
        - never empty
        """

        if not isinstance(tasks, list):
            tasks = []

        clean = []
        seen = set()

        for t in tasks:
            if isinstance(t, dict):
                name = t.get("description") or t.get("task") or t.get("name")
            else:
                name = t

            if not isinstance(name, str):
                continue

            name = name.strip()
            key = name.lower()

            if name and key not in seen:
                seen.add(key)
                clean.append(name.lower())

        if not clean:
            clean = [fallback.lower()]

        return clean