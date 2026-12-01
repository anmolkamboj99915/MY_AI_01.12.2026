from typing import List
from .graph_models import TaskGraph, TaskNode


class GraphMerger:
    """
    Safe Graph Merger (Stage 17–18 support)

    Responsibilities:
    - merge multiple TaskGraph objects
    - prevent node ID collisions
    - preserve dependencies
    - NEVER mutate input graphs
    """

    def merge(self, graphs: List[TaskGraph]) -> TaskGraph:
        merged = TaskGraph()

        if not isinstance(graphs, list):
            return merged

        seen_ids = set()
        id_map = {}
        global_id_map = {}

        # -------------------------
        # PASS 1: COLLECT ALL NODES
        # -------------------------
        all_nodes = []

        for g_idx, graph in enumerate(graphs):
            if isinstance(graph, TaskGraph):
                for node in graph.get_all_nodes():
                    all_nodes.append((g_idx, node))

        all_nodes.sort(
            key=lambda x: (
                x[0],
                getattr(x[1], "id", "") or ""
            )
        )

        # -------------------------
        # PASS 2: BUILD ID MAP
        # -------------------------
        for g_idx, node in all_nodes:
            if not isinstance(node, TaskNode):
                continue

            original_id = getattr(node, "id", getattr(node, "task_id", None))

            if not isinstance(original_id, str) or not original_id.strip():
                original_id = f"__temp_{g_idx}_{id(node)}"

            key = (g_idx, original_id)

            node_id = original_id

            if not node_id or node_id in seen_ids:
                node_id = self._generate_unique_id(node_id, seen_ids)

            seen_ids.add(node_id)
            id_map[key] = node_id
            if original_id not in global_id_map:
                global_id_map[original_id] = []

            if node_id not in global_id_map[original_id]:
                global_id_map[original_id].append(node_id)

        # -------------------------
        # PASS 3: CREATE NEW GRAPH
        # -------------------------
        for g_idx, node in all_nodes:
            if not isinstance(node, TaskNode):
                continue
            
            # normalize original_id same as PASS 2
            original_id = getattr(node, "id", getattr(node, "task_id", None))
            if not isinstance(original_id, str) or not original_id.strip():
                original_id = f"__temp_{g_idx}_{id(node)}"

            metadata = dict(node.metadata) if isinstance(node.metadata, dict) else {}
            metadata["_original_id"] = original_id
            metadata["_source_graph"] = g_idx

            missing = [
                dep for dep in node.depends_on
                if isinstance(dep, str)
                and not (
                    (g_idx, dep) in id_map
                    or (dep in global_id_map and global_id_map[dep])
                )
            ]

            if missing:
                existing = metadata.get("_missing_dependencies", [])
                metadata["_missing_dependencies"] = list(dict.fromkeys(existing + missing))

            new_node = TaskNode(
                task_id=id_map[(g_idx, original_id)],
                name=node.name,
                depends_on=[
                    id_map[(g_idx, dep)]
                    for dep in node.depends_on
                    if isinstance(dep, str) and (g_idx, dep) in id_map
                ] + [
                    global_id_map[dep][0]
                    for dep in node.depends_on
                    if isinstance(dep, str)
                    and (g_idx, dep) not in id_map
                    and dep in global_id_map
                    and global_id_map[dep]
                ],
                task_type=node.task_type,
                priority=node.priority,
                metadata=metadata
            )

            merged.add_node(new_node)

        return merged

    # -------------------------
    # INTERNALS
    # -------------------------

    def _generate_unique_id(self, base_id: str, seen_ids: set) -> str:
        """
        Ensures unique ID if collision happens
        """

        if not isinstance(base_id, str) or not base_id.strip():
            base_id = "task"

        base_id = base_id.strip()

        counter = 1
        new_id = f"{base_id}_{counter}"

        while new_id in seen_ids:
            counter += 1
            new_id = f"{base_id}_{counter}"

        return new_id