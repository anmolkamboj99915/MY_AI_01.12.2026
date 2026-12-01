from typing import List, Dict, Any

from ..v4.goal_graph_builder import GoalGraphBuilder
from ..v4.dependency_graph import DependencyGraphEngine
from ..v4.execution_planner import ExecutionPlanner


class GoalExecutionEngine:
    """
    Controls execution of MULTI-GOAL systems.

    Responsibilities:
    - convert goals → graph
    - resolve dependencies
    - build execution order
    - execute in SINGLE LOOP

    THIS IS THE ONLY LOOP CONTROLLER FOR GOALS.
    """

    def __init__(self):
        self.goal_graph_builder = GoalGraphBuilder()
        self.dependency_engine = DependencyGraphEngine()
        self.execution_planner = ExecutionPlanner()

    def execute(
        self,
        goals: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Parameters:
        - goals: list of goal dicts
        - execute_goal_fn: function(goal_dict) → result

        Returns:
        - ordered results
        """

        if not isinstance(goals, list) or not goals:
            return []

        # ---------------------------
        # STEP 1: BUILD GOAL GRAPH
        # ---------------------------
        goal_graph = self.goal_graph_builder.build(goals)

        # ---------------------------
        # STEP 2: RESOLVE DEPENDENCIES
        # ---------------------------
        try:
            goal_graph = self.dependency_engine.build_dependencies(goal_graph)
        except Exception:
            pass

        # ---------------------------
        # STEP 3: BUILD EXECUTION PLAN
        # ---------------------------
        execution_plan = self.execution_planner.build_execution_plan(goal_graph)

        if not getattr(execution_plan, "valid", True):
            return []

        # ---------------------------
        # STEP 4: RETURN ORDER ONLY (NO LOOP)
        # ---------------------------

        ordered_goals = []
        seen = set()
        
        node_map = getattr(goal_graph, "nodes", {})
        if not isinstance(node_map, dict):
            node_map = {}

        steps = getattr(execution_plan, "steps", [])
        if not isinstance(steps, list):
            steps = []
        
        for step in steps:
            goal_ids = []

            if isinstance(step, list):
                goal_ids = step

            elif isinstance(step, dict):
                if isinstance(step.get("parallel"), list):
                    goal_ids.extend(step["parallel"])

                if isinstance(step.get("tasks"), list):
                    goal_ids.extend(step["tasks"])

            for goal_id in goal_ids:
                if goal_id in seen:
                    continue

                node = node_map.get(goal_id)
                if not node:
                    continue

                seen.add(goal_id)

                goal_data = node.metadata or {}
                if isinstance(goal_data, dict):
                    ordered_goals.append(goal_data)

        return ordered_goals