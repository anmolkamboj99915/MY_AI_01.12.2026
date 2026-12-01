from core.functions.logging.logger import log_error
from .v1 import PlannerAgent as BasePlanner
from .v3.goal_engine import GoalEngine
from .v7.orchestration_engine import OrchestrationEngine
from .v7.context_builder import ContextBuilder

class PlannerAgent:

    def __init__(self, llm):
        self.base = BasePlanner(llm)
        self.base.create_plan_safe = lambda prompt: self.base.create_plan(prompt)
        # ---------------- V7 ORCHESTRATION ----------------
        self.orchestrator = OrchestrationEngine(self.base)
        self.context_builder = ContextBuilder()
        self.goal_engine = GoalEngine()
        

    def create_plan(self, user_input, context=None):

        try:
            if not isinstance(context, dict):
                context = {}

            goal_data = self.goal_engine.process(user_input)
            
            # ✅ normalize goal_data (CRITICAL SINGLE SOURCE FIX)
            if not isinstance(goal_data, dict):
                goal_data = {}

            if not goal_data:
                goal_data = {
                    "goal": str(user_input),
                    "title": str(user_input)
                }

            built_context = self.context_builder.build(
                user_input=user_input,
                goal_data=goal_data,
                context=context
            )
            
            gd_goals = goal_data.get("goals") if isinstance(goal_data, dict) else None

            if not isinstance(built_context, dict):
                log_error("[PLANNER_AGENT] ContextBuilder returned invalid output")
                built_context = {
                    **(context if isinstance(context, dict) else {}),
                    "goals": (
                        gd_goals
                        if isinstance(gd_goals, list)
                        else [goal_data]
                    )
                }
            
            # ✅ ensure context always carries goals (single source of truth)
            if isinstance(built_context, dict) and "goals" not in built_context:
                if isinstance(goal_data, dict):
                    gd_goal = goal_data.get("goal")

                    if isinstance(gd_goals, list):
                        built_context["goals"] = gd_goals
                    elif isinstance(gd_goal, str) and gd_goal.strip():
                        built_context["goals"] = [goal_data]
            
            raw_goals = (
                built_context.get("goals")
                or (goal_data.get("goals") if isinstance(goal_data, dict) else None)
                or (
                    [goal_data]
                    if isinstance(goal_data, dict)
                    and isinstance((gd_goal := goal_data.get("goal")), str)
                    and gd_goal.strip()
                    else []
                )
            )

            if isinstance(raw_goals, list):
                goals = raw_goals
            elif isinstance(raw_goals, dict):
                goals = [raw_goals]
            else:
                goals = []

            # ✅ sanitize goals (CRITICAL)
            clean_goals = []
            for g in goals:
                if not isinstance(g, dict):
                    continue

                goal_text = g.get("goal") or g.get("title")
                if not isinstance(goal_text, str) or not goal_text.strip():
                    continue

                clean_goals.append({
                    "goal": goal_text.strip(),
                    "title": goal_text.strip(),
                    "depends_on": g.get("depends_on") if isinstance(g.get("depends_on"), list) else []
                })

            goals = clean_goals
            
            # ✅ ensure at least one valid goal
            if not goals:
                goals = [{
                    "goal": str(user_input),
                    "title": str(user_input),
                    "depends_on": []
                }]

            results = self.orchestrator.execute(
                goal_data={
                    "multi_goal": len(goals) > 1,
                    "goals": goals
                },
                context=built_context
            )

            # 🔥 normalize
            if isinstance(results, dict):
                results = [results]
            elif not isinstance(results, list):
                results = [{"error": "invalid_orchestrator_output"}]

            results = [
                r for r in results
                if isinstance(r, dict) and (
                    "project_name" in r
                    or "error" in r
                )
            ]

            if not results:
                return [{
                    "error": "no_valid_plan_generated",
                    "stage": "orchestration"
                }]

            return results

        except Exception as e:
            log_error(f"[PLANNER_AGENT] Failed → {e}")
            return [{
                "error": str(e),
                "stage": "planner_agent"
            }]