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
        
    def _merge_orchestration_results(self, results):
        if isinstance(results, dict):
            if "error" in results:
                return None
            return results

        if not isinstance(results, list):
            return None

        valid_results = [
            r for r in results
            if isinstance(r, dict) and "error" not in r
        ]

        if not valid_results:
            return None

        if len(valid_results) == 1:
            return valid_results[0]

        merged = dict(valid_results[0])
        merged_files = []
        merged_folders = []
        seen_files = set()
        seen_folders = set()

        for result in valid_results:
            for file_item in result.get("files", []) or []:
                path = file_item.get("path") if isinstance(file_item, dict) else file_item
                if not isinstance(path, str) or not path.strip():
                    continue

                key = path.strip().replace("\\", "/").lower()
                if key in seen_files:
                    continue

                seen_files.add(key)
                merged_files.append(file_item)

            for folder in result.get("folders", []) or []:
                if not isinstance(folder, str) or not folder.strip():
                    continue

                key = folder.strip().replace("\\", "/").lower()
                if key in seen_folders:
                    continue

                seen_folders.add(key)
                merged_folders.append(folder)

        merged["files"] = merged_files or merged.get("files", [])
        merged["folders"] = merged_folders or merged.get("folders", [])
        merged["multi_goal_results"] = valid_results
        return merged

    def _is_usable_plan(self, plan):
        if not isinstance(plan, dict) or "error" in plan:
            return False

        project_name = plan.get("project_name")
        files = plan.get("files")

        return (
            isinstance(project_name, str)
            and bool(project_name.strip())
            and isinstance(files, list)
            and bool(files)
        )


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
            plan = self._merge_orchestration_results(results)

            if not self._is_usable_plan(plan):
                try:
                    plan = self.base.create_plan(user_input)
                except Exception as e:
                    log_error(f"[PLANNER_AGENT] Base planner fallback failed â†’ {e}")
                    plan = None

            if not self._is_usable_plan(plan):
                return {
                    "error": "no_valid_plan_generated",
                    "stage": "orchestration"
                }

            return plan

        except Exception as e:
            log_error(f"[PLANNER_AGENT] Failed → {e}")
            return {
                "error": str(e),
                "stage": "planner_agent"
            }
