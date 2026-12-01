from typing import Dict, Any

from .graph_models import TaskGraph, ExecutionPlan
from .graph_validator import GraphValidator


class PlanSimulator:
    """
    Simulates execution BEFORE returning plan.

    Purpose:
    - detect hidden structural issues
    - validate execution feasibility
    - provide scoring signals for refinement loop
    """

    def __init__(self):
        self.validator = GraphValidator()

    # ---------------------------
    # MAIN ENTRY
    # ---------------------------

    def simulate(self, graph: TaskGraph, execution_plan: ExecutionPlan) -> Dict[str, Any]:
        result = {
            "valid": True,
            "issues": [],
            "metrics": {}
        }

        # ---------------------------
        # 1. GRAPH VALIDATION
        # ---------------------------
        validation = self.validator.validate(graph)

        if not validation.get("valid"):
            result["valid"] = False
            result["issues"].extend(validation.get("errors", []))
            return result

        warnings = validation.get("warnings", {})
        if warnings.get("orphans"):
            result["issues"].append({
                "type": "orphan_tasks",
                "details": warnings.get("orphans")
            })

        # ---------------------------
        # EXECUTION PLAN VALIDITY CHECK (CRITICAL)
        # ---------------------------
        if hasattr(execution_plan, "valid") and not execution_plan.valid:
            result["valid"] = False
            result["issues"].append({
                "type": "invalid_execution_plan",
                "reason": getattr(execution_plan, "reason", "unknown")
            })
            return result

        exec_check = self._validate_execution(graph, execution_plan)

        if not exec_check["valid"]:
            result["valid"] = False
            result["issues"].extend(exec_check["issues"])
            return result

        # ---------------------------
        # 3. METRICS (FOR SCORING ENGINE)
        # ---------------------------
        result["metrics"] = self._compute_metrics(graph, execution_plan)

        return result

    # ---------------------------
    # EXECUTION VALIDATION
    # ---------------------------

    def _validate_execution(self, graph: TaskGraph, plan: ExecutionPlan) -> Dict[str, Any]:
        executed = set()
        issues = []

        if not isinstance(plan.steps, list):
            return {
                "valid": False,
                "issues": [{
                    "type": "invalid_plan_structure",
                    "details": "steps must be a list"
                }]
            }

        for step_index, step in enumerate(plan.steps):

            if not isinstance(step, list):
                issues.append({
                    "type": "invalid_step_structure",
                    "step": step_index,
                    "value": step
                })
                continue
            
            # ---------------------------
            # VALID STEP TASK IDS (STRICT)
            # ---------------------------
            valid_step_tasks = []

            for t in step:
                if isinstance(t, str):
                    valid_step_tasks.append(t)
                else:
                    issues.append({
                        "type": "invalid_task_id",
                        "task": t,
                        "step": step_index
                    })

            # ---------------------------
            # INTRA-STEP CYCLE DETECTION (FULL DFS)
            # ---------------------------
            step_set = set(valid_step_tasks)

            visited_cycle_check = {}

            def has_cycle(node_id, visiting):
                if node_id in visiting:
                    visited_cycle_check[node_id] = True
                    return True

                if node_id in visited_cycle_check:
                    return visited_cycle_check[node_id]

                visiting.add(node_id)

                node = graph.get_node(node_id)
                if not node:
                    visiting.discard(node_id)
                    visited_cycle_check[node_id] = False
                    issues.append({
                        "type": "missing_node_in_cycle_check",
                        "task": node_id
                    })
                    return True

                for dep in node.depends_on:
                    if dep in step_set:
                        if has_cycle(dep, visiting):
                            visiting.remove(node_id)
                            visited_cycle_check[node_id] = True
                            return True

                visiting.remove(node_id)
                visited_cycle_check[node_id] = False
                return False

            for task_id in valid_step_tasks:
                if has_cycle(task_id, set()):
                    issues.append({
                        "type": "intra_step_cycle",
                        "tasks": valid_step_tasks,
                        "step": step_index
                    })
                    break

            current_step_set = step_set

            # ---------------------------
            # DEPENDENCY VALIDATION
            # ---------------------------
            for task_id in valid_step_tasks:
                node = graph.get_node(task_id)

                if not node:
                    issues.append({
                        "type": "missing_node",
                        "task": task_id
                    })
                    continue

                for dep in node.depends_on:
                    if dep not in executed and dep not in current_step_set:
                        issues.append({
                            "type": "dependency_violation",
                            "task": task_id,
                            "missing_dependency": dep,
                            "step": step_index
                        })

            # ---------------------------
            # EXECUTION TRACKING
            # ---------------------------
            for task_id in valid_step_tasks:
                if task_id in executed:
                    issues.append({
                        "type": "duplicate_execution",
                        "task": task_id,
                        "step": step_index
                    })
                else:
                    executed.add(task_id)                               

        # ---------------------------
        # COVERAGE CHECK (MISSING EXECUTION)
        # ---------------------------
        all_nodes = set(graph.nodes.keys())
        missing_execution = list(all_nodes - executed)

        if missing_execution:
            issues.append({
                "type": "unexecuted_tasks",
                "tasks": missing_execution
            })

        return {
            "valid": len(issues) == 0,
            "issues": issues
        }
        
    # ---------------------------
    # METRICS (IMPORTANT FOR FUTURE STAGES)
    # ---------------------------

    def _compute_metrics(self, graph: TaskGraph, plan: ExecutionPlan) -> Dict[str, Any]:
        total_tasks = len(graph.nodes)
        total_steps = len(plan.steps)

        parallel_steps = 0
        max_parallel = 0

        for step in plan.steps:
            if isinstance(step, list):
                count = len(step)

                if count > 1:
                    parallel_steps += 1

                if count > max_parallel:
                    max_parallel = count

        return {
            "total_tasks": total_tasks,
            "total_steps": total_steps,
            "parallel_steps": parallel_steps,
            "max_parallel_tasks": max_parallel
        }