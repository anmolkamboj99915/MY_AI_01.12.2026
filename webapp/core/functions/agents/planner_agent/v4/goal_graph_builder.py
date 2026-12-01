from typing import List, Dict, Any
from .graph_models import TaskGraph, TaskNode


class GoalGraphBuilder:
    """
    Converts goals → TaskGraph (Goal Graph)

    WHY:
    - Removes fake staged execution
    - Enables real dependency-driven goal execution
    - Reuses TaskGraph system (single abstraction)

    SAFE:
    - handles bad inputs
    - never crashes
    """

    def __init__(self):
        pass
    
    def _normalize_key(self, value: str) -> str:
        return value.strip().lower()

    def build(self, goals: List[Dict[str, Any]]) -> TaskGraph:
        graph = TaskGraph()

        if not isinstance(goals, list):
            return graph

        normalized = self._normalize_goals(goals)

        for idx, goal in enumerate(normalized):
            node = self._create_node(goal, idx)
            if node:
                graph.add_node(node)
        
        # --- FIX: resolve dependency names → node_ids ---
        name_to_id = {}

        for node in graph.nodes.values():
            name = getattr(node, "name", None)

            if not isinstance(name, str) or not name.strip():
                continue

            key = self._normalize_key(name)

            if key not in name_to_id:
                node_id = getattr(node, "task_id", getattr(node, "id", None))

                if isinstance(node_id, str) and node_id.strip():
                    name_to_id[key] = node_id

        for node in graph.nodes.values():
            node_id = getattr(node, "task_id", getattr(node, "id", None))

            if not isinstance(node_id, str) or not node_id.strip():
                continue

            resolved = []
            missing = []

            deps = node.depends_on if isinstance(node.depends_on, list) else []

            for dep in deps:
                if isinstance(dep, str):
                    key = self._normalize_key(dep)

                    if key in name_to_id:
                        resolved.append(name_to_id[key])
                    else:
                        missing.append(dep)

            # attach debug info (NO silent drop)
            if missing:
                meta = node.metadata if isinstance(node.metadata, dict) else {}

                existing = meta.get("_missing_dependencies", [])
                meta["_missing_dependencies"] = list(dict.fromkeys(existing + missing))

                node.metadata = meta

            node.depends_on = list(dict.fromkeys(
                d for d in resolved
                if d != node_id
            ))

        return graph

    # -------------------------
    # INTERNAL HELPERS
    # -------------------------

    def _normalize_goals(self, goals: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Ensures:
        - valid goal name
        - clean dependency list
        - no duplicates
        """
        normalized = []
        seen = set()

        for g in goals:
            if not isinstance(g, dict):
                continue

            title = g.get("goal") or g.get("title")
            if not isinstance(title, str):
                continue

            title = title.strip()
            if not title:
                continue

            key = self._normalize_key(title)
            if key in seen:
                continue

            seen.add(key)

            depends_on = g.get("depends_on", [])
            if not isinstance(depends_on, list):
                depends_on = []

            clean_deps = [
                self._normalize_key(d)
                for d in depends_on
                if isinstance(d, str) and d.strip()
            ]

            normalized.append({
                "name": title,
                "depends_on": clean_deps,
                "metadata": dict(g)
            })

        return normalized

    def _create_node(self, goal: Dict[str, Any], index: int) -> TaskNode:
        try:
            name = goal.get("name", "").strip()
            if not name:
                return None

            node_id = self._generate_id(name, index)

            return TaskNode(
                task_id=node_id,
                name=name,
                depends_on=list(goal.get("depends_on", [])),
                task_type="goal",
                priority=1,
                metadata=goal.get("metadata", {})
            )

        except Exception:
            return None

    def _generate_id(self, name: str, index: int) -> str:
        base = name.lower().replace(" ", "_")
        base = "".join(c for c in base if c.isalnum() or c == "_")

        if not base:
            base = "goal"

        return f"{base}_{index}"