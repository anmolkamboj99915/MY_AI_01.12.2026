from typing import List, Dict, Any

from .graph_models import TaskNode, TaskGraph


class TaskGraphBuilder:
    """
    Converts raw tasks (from GoalExpander / existing system)
    into a structured TaskGraph.

    IMPORTANT:
    - Does NOT assume perfect input
    - Handles both:
        - list[str]
        - list[dict]
    - NEVER crashes (safe fallback)
    """

    def __init__(self):
        pass

    # ---------------------------
    # MAIN ENTRY
    # ---------------------------

    def build(self, tasks: List[Any]) -> TaskGraph:
        graph = TaskGraph()
        name_to_id = {}
        if not isinstance(tasks, list):
            return graph

        tasks = self._expand_tasks(tasks)
        normalized_tasks = self._normalize_tasks(tasks)

        for idx, task in enumerate(normalized_tasks):
            node = self._create_node(task, idx)

            if node:
                name_key = node.name.lower().replace(" ", "_")
                name_key = "".join(c for c in name_key if c.isalnum() or c == "_")
                name_to_id[name_key] = node.id

                graph.add_node(node)
                
        # 🔥 FIX dependency IDs using mapping
        for node in graph.nodes.values():
            if not hasattr(node, "depends_on"):
                continue

            fixed = []
            for dep in node.depends_on:
                normalized_dep = "".join(c for c in dep if c.isalnum() or c == "_")
                if normalized_dep in name_to_id:
                    fixed.append(name_to_id[normalized_dep])

            node.depends_on = fixed

        return graph
    
    
    def _expand_tasks(self, tasks: List[Any]) -> List[Any]:
        expanded = []

        for t in tasks:
            if isinstance(t, str):
                t_lower = t.lower()

                # 🔥 backend expansion
                if "backend api" in t_lower:
                    expanded.extend([
                        {"name": "design api routes", "depends_on": []},
                        {"name": "create controllers", "depends_on": ["design api routes"]},
                        {"name": "setup database models", "depends_on": []},
                        {"name": "implement business logic", "depends_on": ["create controllers", "setup database models"]},
                        {"name": "add validation", "depends_on": ["implement business logic"]},
                        {"name": "integrate authentication", "depends_on": ["implement business logic"]}
                    ])
                    continue

                # 🔥 frontend expansion
                if "frontend" in t_lower:
                    expanded.extend([
                        {"name": "design ui components"},
                        {"name": "setup routing", "depends_on": ["design ui components"]},
                        {"name": "connect api", "depends_on": ["setup routing"]},
                        {"name": "handle state management", "depends_on": ["connect api"]}
                    ])
                    continue

            # fallback
            expanded.append(t)

        return expanded

    # ---------------------------
    # NORMALIZATION
    # ---------------------------

    def _normalize_tasks(self, tasks: List[Any]) -> List[Dict[str, Any]]:
        normalized = []
        seen_names = set()

        for t in tasks:
            # ---------------------------
            # STRING TASK
            # ---------------------------
            if isinstance(t, str):
                clean = t.strip()
                if not clean:
                    continue

                key = clean.lower().replace(" ", "_")
                key = "".join(c for c in key if c.isalnum() or c == "_")

                if key in seen_names:
                    continue

                seen_names.add(key)

                normalized.append({
                    "name": clean,
                    "depends_on": [],
                    "type": "general",
                    "priority": len(normalized) + 1,
                    "metadata": {"source": "string_task"}
                })

            # ---------------------------
            # DICT TASK (existing system)
            # ---------------------------
            elif isinstance(t, dict):
                name = t.get("description") or t.get("task") or t.get("name")

                if not isinstance(name, str) or not name.strip():
                    continue

                clean_name = name.strip()
                key = clean_name.lower().replace(" ", "_")
                key = "".join(c for c in key if c.isalnum() or c == "_")

                if key in seen_names:
                    continue

                seen_names.add(key)

                normalized.append({
                    "name": clean_name,
                    "depends_on": t.get("depends_on", []),
                    "type": t.get("type", "general"),
                    "priority": t.get("priority"),
                    "metadata": t
                })

        return normalized

    # ---------------------------
    # NODE CREATION
    # ---------------------------

    def _create_node(self, task: Dict[str, Any], index: int) -> TaskNode:
        try:
            name = task.get("name", "").strip()
            if not name:
                return None

            task_id = self._generate_task_id(name, index)

            depends_on = task.get("depends_on", [])
            if not isinstance(depends_on, list):
                depends_on = []

            # ✅ normalize dependency names (match node naming)
            depends_on_clean = []
            for d in depends_on:
                if isinstance(d, str):
                    clean = d.strip()
                    if clean:
                        key = clean.lower().replace(" ", "_")
                        key = "".join(c for c in key if c.isalnum() or c == "_")

                        # 🔥 FIX: match node ID format
                        depends_on_clean.append(key)

            depends_on = depends_on_clean

            task_type = task.get("type", "general")
            priority = task.get("priority")
            if not isinstance(priority, int):
                priority = index + 1
            metadata = task.get("metadata", {})

            return TaskNode(
                task_id=task_id,
                name=name,
                depends_on=depends_on,
                task_type=task_type,
                priority=priority,
                metadata=metadata
            )

        except Exception:
            return None

    # ---------------------------
    # ID GENERATION
    # ---------------------------

    def _generate_task_id(self, name: str, index: int) -> str:
        base = name.lower().replace(" ", "_")

        # safe cleanup
        base = "".join(c for c in base if c.isalnum() or c == "_")

        if not base:
            base = "task"

        return f"{base}_{index}"
    