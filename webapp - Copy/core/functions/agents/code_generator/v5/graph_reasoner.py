from core.functions.logging.logger import log_info, log_error


class GraphReasoner:
    """
    GRAPH REASONING ENGINE

    PURPOSE:
    - Understand system structure
    - Detect critical components
    - Identify weak links & bottlenecks
    """

    def analyze(self, system_map=None):
        try:
            system_map = system_map if isinstance(system_map, dict) else {}

            nodes = system_map.get("nodes", [])
            edges = system_map.get("edges", [])

            node_connections = {}
            for node in nodes:
                try:
                    key = (type(node).__name__, str(node))
                except Exception:
                    continue
                node_connections[key] = 0

            # -------------------------
            # BUILD CONNECTION COUNTS
            # -------------------------
            for edge in edges:
                if not isinstance(edge, dict):
                    continue

                src = edge.get("from")
                dst = edge.get("to")

                try:
                    src = (type(src).__name__, str(src))
                    dst = (type(dst).__name__, str(dst))
                except Exception:
                    continue

                if src in node_connections:
                    node_connections[src] += 1
                if dst in node_connections:
                    node_connections[dst] += 1

            # -------------------------
            # DETECT CRITICAL NODES
            # -------------------------
            critical_nodes = [
                f"{node[0]}:{node[1]}" for node, count in node_connections.items()
                if count >= 3
            ]

            # -------------------------
            # DETECT WEAK LINKS
            # -------------------------
            weak_links = []
            for edge in edges:
                if not isinstance(edge, dict):
                    continue

                weight = edge.get("weight", 1)
                try:
                    weight = float(weight)
                except Exception:
                    weight = 1

                if weight < 0.5:
                    weak_links.append(edge)

            # -------------------------
            # DETECT ISOLATED NODES
            # -------------------------
            isolated_nodes = [
                f"{node[0]}:{node[1]}" for node, count in node_connections.items()
                if count == 0
            ]

            result = {
                "critical_nodes": critical_nodes,
                "weak_links": weak_links,
                "isolated_nodes": isolated_nodes,
                "connection_map": {
                    f"{node[0]}:{node[1]}": count
                    for node, count in node_connections.items()
                }
            }

            log_info(f"[GRAPH_REASONER] Nodes={len(nodes)} Critical={len(critical_nodes)}")

            return result

        except Exception as e:
            log_error(f"[GRAPH_REASONER] Failed → {e}")
            return {
                "critical_nodes": [],
                "weak_links": [],
                "isolated_nodes": [],
                "connection_map": {}
            }