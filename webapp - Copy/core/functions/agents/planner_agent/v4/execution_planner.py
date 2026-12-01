from typing import Dict, Set

from .graph_models import TaskGraph, ExecutionPlan


class ExecutionPlanner:
    """
    Converts TaskGraph → ExecutionPlan

    Responsibilities:
    - resolve execution order
    - group parallel tasks
    - ensure dependency-safe execution
    """

    def __init__(self):
        pass

    # ---------------------------
    # MAIN ENTRY
    # ---------------------------

    def build_execution_plan(self, graph: TaskGraph) -> ExecutionPlan:
        plan = ExecutionPlan()

        if not isinstance(graph, TaskGraph):
            return plan

        nodes = graph.nodes or {}

        if not nodes:
            return plan
        
        
        missing_dependencies = set()
        # ---------------------------
        # BUILD IN-DEGREE MAP
        # ---------------------------
        in_degree: Dict[str, int] = {}
        seen_ids: Set[str] = set()

        for node in nodes.values():
            node_id = getattr(node, "task_id", getattr(node, "id", None))

            if isinstance(node_id, str) and node_id.strip():
                if node_id in seen_ids:
                    plan.mark_invalid(f"duplicate_node_id: {node_id}")
                    return plan

                seen_ids.add(node_id)
                in_degree[node_id] = 0

        for node in nodes.values():
            node_id = getattr(node, "task_id", getattr(node, "id", None))

            if not isinstance(node_id, str) or not node_id.strip():
                continue

            deps = node.depends_on if isinstance(node.depends_on, list) else []

            for dep in deps:
                if not isinstance(dep, str) or not dep.strip():
                    continue

                if dep in in_degree:
                    in_degree[node_id] += 1
                else:
                    if isinstance(node_id, str) and node_id.strip():
                        missing_dependencies.add((node_id, dep))
        
        # ---------------------------
        # BUILD REVERSE GRAPH (OPTIMIZED)
        # ---------------------------
        reverse_graph = {node_id: [] for node_id in in_degree}

        for node in nodes.values():
            node_id = getattr(node, "task_id", getattr(node, "id", None))

            if not isinstance(node_id, str) or not node_id.strip():
                continue

            deps = node.depends_on if isinstance(node.depends_on, list) else []

            for dep in deps:
                if not isinstance(dep, str) or not dep.strip():
                    continue

                if dep in reverse_graph:
                    reverse_graph[dep].append(node_id)
                    
        if missing_dependencies:
            formatted = [
                f"{node}->{dep}"
                for node, dep in sorted(missing_dependencies)
            ]
            plan.mark_invalid(f"missing_dependencies: {', '.join(formatted)}")
            return plan
        
        # ---------------------------
        # INITIAL READY NODES
        # ---------------------------
        ready = sorted([
            node_id
            for node_id, deg in in_degree.items()
            if deg == 0 and isinstance(node_id, str) and node_id.strip()
        ])

        processed: Set[str] = set()

        # ---------------------------
        # KAHN'S ALGORITHM (LEVEL ORDER)
        # ---------------------------
        while ready:
            current_batch = []

            next_ready = []

            for node_id in ready:
                if node_id in processed:
                    continue

                current_batch.append(node_id)
                processed.add(node_id)

            if current_batch:
                plan.add_step(current_batch)

            # reduce dependencies
            for node_id in current_batch:
                for target_id in reverse_graph.get(node_id, []):

                    if in_degree[target_id] > 0:
                        in_degree[target_id] -= 1

                    if (
                        in_degree[target_id] == 0
                        and target_id not in processed
                        and target_id not in next_ready
                    ):
                        next_ready.append(target_id)

            ready = sorted(set(next_ready))
        
        # ---------------------------
        # CYCLE DETECTION (CRITICAL)
        # ---------------------------
        if len(processed) != len(in_degree):
            plan.mark_invalid("cycle_detected")


        return plan