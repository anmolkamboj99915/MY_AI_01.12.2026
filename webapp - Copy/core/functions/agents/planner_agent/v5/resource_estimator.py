from typing import Dict, Any


class ResourceEstimator:
    """
    Estimates resources required for a plan.

    Provides:
    - time estimate
    - complexity level
    - cost estimate
    - structural metrics

    SAFE:
    - works even if graph is missing/partial
    """

    def __init__(self):
        pass

    # -------------------------
    # PUBLIC API
    # -------------------------

    def estimate(self, context: Dict[str, Any]) -> Dict[str, Any]:
        if not isinstance(context, dict):
            return self._empty()

        task_graph = context.get("task_graph")
        execution_plan = context.get("execution_plan")
        features = context.get("features") or []

        if isinstance(features, str):
            features = [features]

        elif isinstance(features, list):
            pass

        elif hasattr(features, "__iter__"):
            features = list(features)[:]

        else:
            features = []

        total_tasks = self._get_task_count(task_graph)
        total_steps, parallel_steps, max_parallel = self._get_execution_metrics(execution_plan)

        complexity = self._estimate_complexity(total_tasks, features)
        time_estimate = self._estimate_time(total_tasks, complexity, parallel_steps)
        cost = self._estimate_cost(complexity, total_tasks)

        return {
            "time_estimate": time_estimate,
            "complexity": complexity,
            "cost": cost,
            "metrics": {
                "total_tasks": total_tasks,
                "total_steps": total_steps,
                "parallel_steps": parallel_steps,
                "max_parallel_tasks": max_parallel
            }
        }

    # -------------------------
    # METRIC EXTRACTION
    # -------------------------

    def _get_task_count(self, graph) -> int:
        try:
            if hasattr(graph, "nodes"):
                nodes = graph.nodes
                try:
                    return len(nodes)
                except TypeError:
                    try:
                        return len(list(nodes))
                    except Exception:
                        return 0
            if isinstance(graph, dict):
                nodes = graph.get("nodes", [])
                if isinstance(nodes, list):
                    return len(nodes)
                if isinstance(nodes, dict):
                    return len(nodes)
                return 0
        except Exception:
            pass
        return 0

    def _get_execution_metrics(self, plan):
        try:
            if hasattr(plan, "steps"):
                raw_steps = plan.steps
                steps = raw_steps if isinstance(raw_steps, list) else []
            elif isinstance(plan, dict):
                steps = plan.get("steps", [])
            else:
                steps = []

            total_steps = len(steps)
            parallel_steps = 0
            max_parallel = 0

            for step in steps:
                count = 0

                if isinstance(step, list):
                    count = len(step)

                elif isinstance(step, dict):
                    # 🔥 support structured parallel formats
                    count_parallel = 0

                    if isinstance(step.get("parallel"), list):
                        count_parallel += len(step["parallel"])

                    if isinstance(step.get("tasks"), list):
                        count_parallel += len(step["tasks"])

                    if count_parallel > 0:
                        count = count_parallel
                    else:
                        # fallback: treat as single task step
                        count = 1

                if count > 1:
                    parallel_steps += 1

                if count > max_parallel:
                    max_parallel = count

            return total_steps, parallel_steps, max_parallel

        except Exception:
            return 0, 0, 0

    # -------------------------
    # ESTIMATION LOGIC
    # -------------------------

    def _estimate_complexity(self, total_tasks: int, features) -> str:
        if total_tasks <= 2 and len(features) <= 2:
            return "low"
        elif total_tasks <= 6:
            return "medium"
        elif total_tasks <= 10:
            return "high"
        return "very_high"

    def _estimate_time(self, total_tasks: int, complexity: str, parallel_steps: int) -> str:
        base_hours_per_task = {
            "low": 1,
            "medium": 2,
            "high": 4,
            "very_high": 6
        }

        hours = total_tasks * base_hours_per_task.get(complexity, 2)

        # parallelism reduces time
        if parallel_steps > 0:
            hours *= 0.75

        if hours < 8:
            return f"{int(hours)} hours"
        elif hours < 40:
            return f"{round(hours / 8, 1)} days"
        else:
            return f"{round(hours / 40, 1)} weeks"

    def _estimate_cost(self, complexity: str, total_tasks: int) -> str:
        if complexity == "low":
            return "low"
        elif complexity == "medium":
            return "medium"
        elif complexity == "high":
            return "high"
        return "very_high"

    # -------------------------
    # FALLBACK
    # -------------------------

    def _empty(self):
        return {
            "time_estimate": "unknown",
            "complexity": "unknown",
            "cost": "unknown",
            "metrics": {
                "total_tasks": 0,
                "total_steps": 0,
                "parallel_steps": 0,
                "max_parallel_tasks": 0
            }
        }