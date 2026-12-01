from typing import List, Dict

from .graph_models import TaskGraph, TaskNode


class DependencyGraphEngine:
    """
    Enhances TaskGraph by:
    - resolving dependencies
    - inferring missing dependencies (basic intelligence)
    - ensuring graph consistency
    """

    def __init__(self):
        pass

    def _normalize_key(self, value: str) -> str:
        value = value.strip().lower().replace(" ", "_")
        return "".join(c for c in value if c.isalnum() or c == "_")
    # ---------------------------
    # MAIN ENTRY
    # ---------------------------

    def build_dependencies(self, graph: TaskGraph) -> TaskGraph:
        if not isinstance(graph, TaskGraph):
            return graph

        nodes = graph.get_all_nodes()

        if not nodes:
            return graph

        name_to_id = self._map_names_to_ids(nodes)

        # ---------------------------
        # STEP 1: CLEAN DEPENDENCIES
        # ---------------------------
        node_ids = set()

        for n in nodes:
            nid = getattr(n, "task_id", getattr(n, "id", None))

            if isinstance(nid, str):
                nid = nid.strip()
                if nid:
                    node_ids.add(nid)

        for node in nodes:
            clean_deps = []

            deps = node.depends_on if isinstance(node.depends_on, list) else []
            for dep in deps:
                if not isinstance(dep, str):
                    continue

                key = self._normalize_key(dep)

                if key in name_to_id:
                    mapped_id = name_to_id[key]
                    if isinstance(mapped_id, str) and mapped_id.strip():
                        clean_deps.append(mapped_id)

                dep_clean = dep.strip()

                if dep_clean in node_ids:
                    clean_deps.append(dep_clean)

            node.depends_on = list(dict.fromkeys(clean_deps))

        # ---------------------------
        # STEP 2: AUTO-INFER DEPENDENCIES
        # ---------------------------
        self._infer_dependencies(nodes)

        return graph

    # ---------------------------
    # NAME → ID MAP
    # ---------------------------

    def _map_names_to_ids(self, nodes: List[TaskNode]) -> Dict[str, str]:
        mapping = {}

        for node in nodes:
            if not isinstance(node.name, str):
                continue

            clean = self._normalize_key(node.name)

            node_id = getattr(node, "task_id", getattr(node, "id", None))

            if clean and isinstance(node_id, str) and node_id.strip():
                mapping[clean] = node_id
            

        return mapping

    # ---------------------------
    # DEPENDENCY INFERENCE
    # ---------------------------

    def _infer_dependencies(self, nodes: List[TaskNode]):
        """
        Adds intelligent dependency hints based on keywords.
        (Safe heuristic layer — NOT aggressive)
        """

        keyword_rules = [
            ("setup", []),
            ("config", ["setup"]),
            ("database", ["setup"]),
            ("model", ["database"]),
            ("schema", ["database"]),
            ("api", ["model"]),
            ("route", ["api"]),
            ("frontend", ["api"]),
            ("ui", ["api"]),
            ("test", ["api", "frontend"]),
            ("deploy", ["test"])
        ]

        for node in nodes:
            if not isinstance(node.name, str):
                continue
            
            if not isinstance(node.depends_on, list):
                node.depends_on = []
    
            name = node.name.lower()

            for keyword, required_keywords in keyword_rules:
                if keyword in name:
                    for req in required_keywords:
                        target_node = self._find_by_keyword(nodes, req)
                        if not target_node:
                            continue

                        target_id = getattr(target_node, "task_id", getattr(target_node, "id", None))
                        node_id = getattr(node, "task_id", getattr(node, "id", None))

                        if (
                            isinstance(target_id, str) and target_id.strip()
                            and isinstance(node_id, str) and node_id.strip()
                            and target_id != node_id
                        ):
                            if target_id not in node.depends_on:
                                node.depends_on.append(target_id)

            # remove self-dependency (safety)
            node_id = getattr(node, "task_id", getattr(node, "id", None))
            node.depends_on = [d for d in node.depends_on if d != node_id]
            node.depends_on = list(dict.fromkeys(node.depends_on))

    # ---------------------------
    # FIND NODE BY KEYWORD
    # ---------------------------

    def _find_by_keyword(self, nodes: List[TaskNode], keyword: str):
        key = self._normalize_key(keyword)

        for node in nodes:
            if not isinstance(node.name, str):
                continue

            node_key = self._normalize_key(node.name)

            if key in node_key:
                return node

        return None
    
    # ===========================
    # GOAL LEVEL DEPENDENCY GRAPH
    # ===========================

    def build_goal_execution_plan(self, goals: List[dict]) -> List[List[dict]]:
        """
        Converts goal list → execution stages (like task execution planner)

        Output:
        [
            [goal1],
            [goal2, goal3],  # parallel
            [goal4]
        ]
        """

        if not isinstance(goals, list):
            return []

        # ---------------------------
        # NORMALIZE GOALS
        # ---------------------------
        normalized = []
        goal_map = {}

        for idx, g in enumerate(goals):
            if not isinstance(g, dict):
                continue

            title = g.get("goal") or g.get("title")
            if not isinstance(title, str) or not title.strip():
                continue

            title = title.strip()

            depends_on = g.get("depends_on", [])
            if not isinstance(depends_on, list):
                depends_on = []

            node = {
                "id": f"goal_{idx}",
                "title": title,
                "depends_on": depends_on,
                "raw": g
            }

            normalized.append(node)
            goal_map[self._normalize_key(title)] = node["id"]

        # ---------------------------
        # CONVERT DEPENDENCIES → IDs
        # ---------------------------
        for idx, node in enumerate(normalized):
            clean_deps = []

            for dep in node["depends_on"]:
                if isinstance(dep, int):
                    if 0 <= dep < len(normalized) and dep != idx:
                        clean_deps.append(f"goal_{dep}")
                elif isinstance(dep, str):
                    key = self._normalize_key(dep)
                    if key in goal_map:
                        clean_deps.append(goal_map[key])

            node["depends_on"] = clean_deps

        # ---------------------------
        # BUILD IN-DEGREE
        # ---------------------------
        in_degree = {n["id"]: 0 for n in normalized}

        for node in normalized:
            for dep in node["depends_on"]:
                if dep in in_degree:
                    in_degree[node["id"]] += 1

        # ---------------------------
        # BUILD REVERSE GRAPH
        # ---------------------------
        reverse_graph = {n["id"]: [] for n in normalized}

        for node in normalized:
            for dep in node["depends_on"]:
                if dep in reverse_graph:
                    reverse_graph[dep].append(node["id"])
            
        # ---------------------------
        # EXECUTION GROUPING (KAHN)
        # ---------------------------
        ready = sorted([nid for nid, deg in in_degree.items() if deg == 0])
        processed = set()
        result = []

        id_to_node = {n["id"]: n for n in normalized}

        while ready:
            current_batch = []
            next_ready = []

            for nid in ready:
                if nid in processed:
                    continue

                current_batch.append(id_to_node[nid]["raw"])
                processed.add(nid)

            if current_batch:
                result.append(current_batch)

            # reduce dependencies
            for nid in ready:
                for target_id in reverse_graph.get(nid, []):

                    if in_degree[target_id] > 0:
                        in_degree[target_id] -= 1

                    if (
                        in_degree[target_id] == 0
                        and target_id not in processed
                        and target_id not in next_ready
                    ):
                        next_ready.append(target_id)

            ready = sorted(next_ready)
        
        # ---------------------------
        # CYCLE DETECTION FALLBACK
        # ---------------------------
        if len(processed) < len(normalized):
            remaining = [
                id_to_node[nid]["raw"]
                for nid in in_degree
                if nid not in processed
            ]
            if remaining:
                result.append(remaining)

        return result