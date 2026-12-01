from typing import List, Dict, Any


class TaskNode:
    """
    Standard representation of a task in the planning graph.
    This becomes the SINGLE SOURCE OF TRUTH for all planning stages.
    """

    def __init__(
        self,
        task_id: str,
        name: str,
        depends_on: List[str] = None,
        task_type: str = "general",
        priority: int = 1,
        metadata: Dict[str, Any] = None
    ):
        if not isinstance(task_id, str) or not task_id.strip():
            raise ValueError("TaskNode requires a valid non-empty string task_id")
        self.id = task_id.strip()
        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"TaskNode '{task_id}' requires a valid name")

        self.name = name.strip()

        # ✅ normalize dependencies
        if isinstance(depends_on, list):
            clean_deps = []
            seen = set()

            for d in depends_on:
                if isinstance(d, str):
                    dep = d.strip()
                    if dep and dep != self.id and dep not in seen:
                        clean_deps.append(dep)
                        seen.add(dep)

            self.depends_on = clean_deps
        else:
            self.depends_on = []
        self.task_type = str(task_type).strip() if isinstance(task_type, str) else "general"

        try:
            self.priority = int(priority)
        except Exception:
            self.priority = 1

        self.metadata = dict(metadata) if isinstance(metadata, dict) else {}

    # ---------------------------
    # SERIALIZATION
    # ---------------------------

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "depends_on": self.depends_on,
            "type": self.task_type,
            "priority": self.priority,
            "metadata": self.metadata
        }

    @staticmethod
    def from_dict(data: Dict[str, Any]):
        if not isinstance(data, dict):
            return None

        task_id = data.get("id")
        name = data.get("name")

        if not isinstance(task_id, str) or not task_id.strip():
            return None

        if not isinstance(name, str) or not name.strip():
            return None

        try:
            return TaskNode(
                task_id=task_id,
                name=name,
                depends_on=data.get("depends_on", []),
                task_type=data.get("type", "general"),
                priority=data.get("priority", 1),
                metadata=data.get("metadata", {})
            )
        except Exception:
            return None


class TaskGraph:
    """
    Graph container for all tasks.
    Handles node storage + quick lookup.
    """

    def __init__(self):
        self.nodes: Dict[str, TaskNode] = {}

    # ---------------------------
    # ADD NODE
    # ---------------------------

    def add_node(self, node: TaskNode):

        if not isinstance(node, TaskNode):
            return

        if not node.id:
            return

        # validate dependencies exist (soft check for now)
        for dep in node.depends_on:
            if dep == node.id:
                continue  # avoid self-loop crash

        if node.id not in self.nodes:
            self.nodes[node.id] = node

    # ---------------------------
    # GET NODE
    # ---------------------------

    def get_node(self, node_id: str):
        if not isinstance(node_id, str):
            return None

        return self.nodes.get(node_id)

    # ---------------------------
    # GET ALL NODES
    # ---------------------------

    def get_all_nodes(self) -> List[TaskNode]:
        return list(self.nodes.values())
    
    def validate(self) -> bool:
        if not self.nodes:
            return False

        visited = set()

        for start in self.nodes:
            if start in visited:
                continue

            visiting = set()
            stack = [(start, False)]
            in_stack = {start}

            while stack:
                node_id, processed = stack.pop()

                if processed:
                    visiting.discard(node_id)
                    visited.add(node_id)
                    in_stack.discard(node_id)
                    continue

                if node_id in visiting:
                    return False  # cycle

                node = self.nodes.get(node_id)
                if not node:
                    return False

                visiting.add(node_id)
                stack.append((node_id, True))

                for dep in node.depends_on:
                    if dep not in self.nodes:
                        return False

                    if dep not in visited and dep not in in_stack:
                        stack.append((dep, False))
                        in_stack.add(dep)

        return True

    def get_dependents(self, node_id: str) -> List[TaskNode]:
        return [
            node for node in self.nodes.values()
            if node_id in node.depends_on
        ]
    
    # ---------------------------
    # SERIALIZATION
    # ---------------------------

    def to_dict(self) -> Dict[str, Any]:
        return {
            "nodes": [node.to_dict() for node in self.nodes.values()]
        }

    @staticmethod
    def from_dict(data: Dict[str, Any]):
        graph = TaskGraph()

        if not isinstance(data, dict):
            return graph

        nodes = data.get("nodes", [])

        if not isinstance(nodes, list):
            return graph

        for n in nodes:
            node = TaskNode.from_dict(n)
            if node:
                graph.add_node(node)

        return graph


class ExecutionPlan:
    """
    Final execution structure derived from graph.

    Supports:
    - ordered steps
    - parallel execution groups
    """

    def __init__(self):
        self.steps: List[List[str]] = []
        self.valid: bool = True
        self.reason: str = ""
        self._seen = set()
        self._ordered_seen = []

    def add_step(self, task_ids: List[str]):
        if not isinstance(task_ids, list):
            return

        clean = [
            str(t).strip()
            for t in task_ids
            if isinstance(t, str) and t.strip() and str(t).strip() not in self._seen
        ]

        if clean:
            self.steps.append(clean)
            for t in clean:
                if t not in self._seen:
                    self._seen.add(t)
                    self._ordered_seen.append(t)
            
    def mark_invalid(self, reason: str):
        self.valid = False
        self.reason = str(reason or "unknown")
    

    def to_dict(self) -> Dict[str, Any]:
        return {
            "steps": self.steps,
            "valid": self.valid,
            "reason": self.reason
        }