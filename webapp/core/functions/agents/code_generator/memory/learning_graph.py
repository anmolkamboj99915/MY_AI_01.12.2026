from core.functions.logging.logger import log_info, log_error


class LearningGraph:
    """
    Stage-4 Learning Graph

    Purpose:
    - Store structured relationships between:
        - patterns
        - mistakes
        - features
        - files

    - Enables:
        - pattern linking
        - mistake correlation
        - smarter future generation (Stage-5 ready)

    NOTE:
    - In-memory lightweight graph (safe)
    - Can be extended to persistent graph DB later
    """

    def __init__(self):
        self._nodes = {}
        self._edges = {}

    # ---------------------------
    # SAFETY HELPERS
    # ---------------------------

    def _safe_str(self, value):
        try:
            return str(value).strip()
        except Exception:
            return ""

    def _safe_dict(self, data):
        return data if isinstance(data, dict) else {}

    def _safe_list(self, data):
        if isinstance(data, (list, tuple, set)):
            return list(data)
        return []

    def _normalize_key(self, text):
        return self._safe_str(text).lower()

    # ---------------------------
    # NODE MANAGEMENT
    # ---------------------------

    def add_node(self, node_id, data=None):
        try:
            node_id = self._normalize_key(node_id)
            if not node_id:
                return

            if node_id not in self._nodes:
                self._nodes[node_id] = {
                    "data": self._safe_dict(data),
                    "connections": set()
                }
            else:
                # 🔧 FIX: merge data if node already exists
                if isinstance(data, dict):
                    self._nodes[node_id]["data"].update(data)

        except Exception as e:
            log_error(f"[LEARNING_GRAPH] Add node failed → {e}")

    def update_node(self, node_id, data):
        try:
            node_id = self._normalize_key(node_id)
            if node_id not in self._nodes:
                self.add_node(node_id, data)
                return

            node = self._nodes[node_id]
            if isinstance(data, dict):
                node["data"].update(data)

        except Exception as e:
            log_error(f"[LEARNING_GRAPH] Update node failed → {e}")

    # ---------------------------
    # EDGE MANAGEMENT
    # ---------------------------

    def connect(self, source, target, relation="related"):
        try:
            source = self._normalize_key(source)
            target = self._normalize_key(target)

            if not source or not target:
                return

            self.add_node(source)
            self.add_node(target)

            key = (source, target)

            if key not in self._edges:
                self._edges[key] = {
                    "relation": relation,
                    "weight": 1
                }
            else:
                self._edges[key]["weight"] += 1

            self._nodes[source]["connections"].add(target)

        except Exception as e:
            log_error(f"[LEARNING_GRAPH] Connect failed → {e}")

    # ---------------------------
    # LEARNING INGESTION
    # ---------------------------

    def ingest(self, learning_items):
        """
        Convert learning into graph structure
        """
        try:
            items = self._safe_list(learning_items)

            for item in items:
                if not isinstance(item, dict):
                    continue

                content = self._safe_str(item.get("content"))
                file = self._safe_str(item.get("file"))
                ltype = self._safe_str(item.get("type"))
                source = self._safe_str(item.get("source"))

                if not content:
                    continue

                # create main node
                self.add_node(content, {
                    "type": ltype,
                    "source": source
                })

                # link to file
                if file:
                    self.add_node(file, {"type": "file"})
                    self.connect(content, file, "affects")

                # link to type
                if ltype:
                    self.add_node(ltype, {"type": "category"})
                    self.connect(content, ltype, "is_type")
                    
                    
                # 🔧 FIX: link to source (restored)
                if source:
                    self.add_node(source, {"type": "source"})
                    self.connect(content, source, "origin")

                # 🔧 FIX: link features (if present)
                features = item.get("features", [])
                if isinstance(features, (list, tuple, set)):
                    for f in features:
                        f_clean = self._safe_str(f)
                        if f_clean:
                            self.add_node(f_clean, {"type": "feature"})
                            self.connect(content, f_clean, "has_feature")

            log_info(f"[LEARNING_GRAPH] Ingested → {len(items)} items")

        except Exception as e:
            log_error(f"[LEARNING_GRAPH] Ingest failed → {e}")

    # ---------------------------
    # QUERY
    # ---------------------------

    def get_related(self, node_id, limit=10):
        try:
            node_id = self._normalize_key(node_id)

            if node_id not in self._nodes:
                return []

            connections = list(self._nodes[node_id]["connections"])

            return connections[:limit]

        except Exception as e:
            log_error(f"[LEARNING_GRAPH] Query failed → {e}")
            return []

    def get_strong_connections(self, node_id, min_weight=2):
        try:
            node_id = self._normalize_key(node_id)

            strong = []

            for (src, tgt), data in self._edges.items():
                if src == node_id and data.get("weight", 0) >= min_weight:
                    strong.append(tgt)

            return strong[:10]

        except Exception as e:
            log_error(f"[LEARNING_GRAPH] Strong connection failed → {e}")
            return []

    # ---------------------------
    # INSIGHTS
    # ---------------------------

    def get_common_patterns(self, limit=10):
        """
        Find frequently occurring patterns
        """
        try:
            freq = {}

            for (src, _), data in self._edges.items():
                freq[src] = freq.get(src, 0) + data.get("weight", 1)

            sorted_items = sorted(
                freq.items(),
                key=lambda x: x[1],
                reverse=True
            )

            return [k for k, _ in sorted_items[:limit]]

        except Exception as e:
            log_error(f"[LEARNING_GRAPH] Pattern analysis failed → {e}")
            return []

    def get_problematic_areas(self, limit=10):
        """
        Detect nodes linked to mistakes frequently
        """
        try:
            problem_nodes = []

            for node_id, node_data in self._nodes.items():
                ltype = str(node_data["data"].get("type", "")).lower()

                if ltype in ["issue", "error", "bug", "failure", "mistake"]:
                    problem_nodes.append(node_id)

            return problem_nodes[:limit]

        except Exception as e:
            log_error(f"[LEARNING_GRAPH] Problem analysis failed → {e}")
            return []

    # ---------------------------
    # STATS
    # ---------------------------

    def stats(self):
        try:
            return {
                "nodes": len(self._nodes),
                "edges": len(self._edges)
            }
        except Exception as e:
            log_error(f"[LEARNING_GRAPH] Stats failed → {e}")
            return {
                "nodes": 0,
                "edges": 0
            }