from typing import List, Dict, Any
from .task_graph_builder import TaskGraphBuilder
from .graph_models import TaskGraph


class MultiGoalTaskConnector:
    """
    Stage 16–18 Bridge

    Responsibilities:
    - unify tasks across multiple goals
    - build a single shared TaskGraph
    - provide goal-specific task access
    - NEVER break existing single-goal flow
    """

    def __init__(self):
        self.builder = TaskGraphBuilder()

    # -------------------------
    # MAIN CONNECTOR
    # -------------------------

    def connect(self, goals: List[Dict[str, Any]]) -> TaskGraph:
        """
        Builds ONE unified graph from ALL goals

        Output:
        - TaskGraph (shared across goals)
        """

        graph = TaskGraph()

        if not isinstance(goals, list):
            return graph

        all_tasks = []
        seen = set()

        for g in goals:
            if not isinstance(g, dict):
                continue

            tasks = g.get("tasks")

            if not isinstance(tasks, list) or not tasks:
                fallback = g.get("goal") or g.get("title")

                if isinstance(fallback, str) and fallback.strip():
                    tasks = [fallback.strip()]
                else:
                    tasks = []

            if not isinstance(tasks, list):
                continue

            for t in tasks:
                if not isinstance(t, str):
                    continue

                clean = t.strip()

                if not clean or not clean.isprintable():
                    continue

                key = clean.lower()

                if key not in seen:
                    seen.add(key)
                    all_tasks.append(clean)

        if not all_tasks:
            return graph

        normalized_tasks = [
            t.strip().lower()
            for t in all_tasks
            if isinstance(t, str) and t.strip()
        ]

        graph = self.builder.build(normalized_tasks)
        return graph.to_dict() if hasattr(graph, "to_dict") else {}

    # -------------------------
    # GOAL → TASK EXTRACTION
    # -------------------------

    def get_tasks_for_goal(
        self,
        goal: Dict[str, Any]
    ) -> List[str]:
        """
        Returns tasks for a specific goal

        IMPORTANT:
        - does NOT mutate graph
        - safe fallback if graph missing
        """

        if not isinstance(goal, dict):
            return []

        tasks = goal.get("tasks")

        if not isinstance(tasks, list) or not tasks:
            fallback = goal.get("goal") or goal.get("title")

            if isinstance(fallback, str) and fallback.strip():
                tasks = [fallback.strip()]
            else:
                tasks = []

        if not isinstance(tasks, list):
            return []

        clean = []
        seen = set()

        for t in tasks:
            if not isinstance(t, str):
                continue

            t = t.strip()

            if not t or not t.isprintable():
                continue

            key = t.lower()

            if key not in seen:
                seen.add(key)
                clean.append(t)

        return clean
    