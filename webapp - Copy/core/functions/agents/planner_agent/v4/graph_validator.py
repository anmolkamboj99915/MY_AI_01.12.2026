from typing import Set

from .graph_models import TaskGraph


class GraphValidator:
    """
    Validates TaskGraph integrity.

    Checks:
    - circular dependencies
    - invalid references
    - orphan nodes (optional soft check)
    """

    def __init__(self):
        pass

    # ---------------------------
    # MAIN ENTRY
    # ---------------------------

    def validate(self, graph: TaskGraph) -> dict:
        if not isinstance(graph, TaskGraph):
            return self._fail("invalid_graph")

        try:
            # 1. invalid references
            invalid_refs = self._find_invalid_references(graph)
            if invalid_refs:
                return self._fail("invalid_dependencies", invalid_refs)

            # 2. cycle detection
            has_cycle = self._has_cycle(graph)
            if has_cycle:
                return self._fail("circular_dependency")

            # 3. orphan check (non-blocking)
            orphans = self._find_orphans(graph)

            return {
                "valid": True,
                "errors": [],
                "warnings": {
                    "orphans": orphans
                }
            }

        except Exception:
            return self._fail("validation_failed")

    # ---------------------------
    # INVALID REFERENCES
    # ---------------------------

    def _find_invalid_references(self, graph: TaskGraph):
        invalid = []

        node_ids = set(graph.nodes.keys())

        for node in graph.get_all_nodes():
            for dep in node.depends_on:
                if dep not in node_ids:
                    invalid.append({
                        "node": node.id,
                        "invalid_dependency": dep
                    })

        return invalid

    # ---------------------------
    # CYCLE DETECTION (DFS)
    # ---------------------------

    def _has_cycle(self, graph: TaskGraph) -> bool:
        visited: Set[str] = set()
        stack: Set[str] = set()

        def dfs(node_id: str) -> bool:
            if node_id in stack:
                return True  # cycle found

            if node_id in visited:
                return False

            stack.add(node_id)
            node = graph.get_node(node_id)

            if not node:
                return True  # invalid graph → force failure

            for dep in node.depends_on:
                if dep not in graph.nodes:
                    continue

                if dfs(dep):
                    return True

            stack.remove(node_id)
            visited.add(node_id)
            return False

        for node_id in graph.nodes.keys():
            if dfs(node_id):
                return True

        return False

    # ---------------------------
    # ORPHAN DETECTION
    # ---------------------------

    def _find_orphans(self, graph: TaskGraph):
        """
        Orphans = nodes that no one depends on AND have no dependencies.
        These might be isolated tasks.
        """

        dependents = set()

        for node in graph.get_all_nodes():
            for dep in node.depends_on:
                dependents.add(dep)

        orphans = []

        nodes = graph.get_all_nodes()

        for node in nodes:
            if not node.depends_on and node.id not in dependents:
                orphans.append(node.id)

        return orphans

    # ---------------------------
    # FAIL RESPONSE
    # ---------------------------

    def _fail(self, error_type, details=None):
        return {
            "valid": False,
            "errors": [
                {
                    "type": error_type,
                    "details": details or []
                }
            ],
            "warnings": {}
        }