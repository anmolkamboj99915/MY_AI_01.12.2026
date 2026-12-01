from core.functions.logging.logger import log_info


class KnowledgeGraphStore:
    """
    Stage 18 → Stage 30 — Persistent Knowledge Graph Store

    Purpose:
    - store concept relationships across queries
    - enable reuse of learned relations
    - support future:
        • multi-hop reasoning
        • graph traversal
        • cross-query intelligence

    Storage Format (in-memory for now):

    self._graph = {
        "concept_a": [
            {"relation": "uses", "target": "concept_b"},
            {"relation": "depends_on", "target": "concept_c"},
        ]
    }

    Rules:
    - NO external DB (yet)
    - NO heavy graph algorithms
    - deterministic + safe
    """

    MAX_NODES = 500
    MAX_EDGES_PER_NODE = 20

    def __init__(self):
        self._graph = {}
        self._order = []

    # --------------------------------------------------
    # STORE RELATIONS
    # --------------------------------------------------

    def add_relations(self, relations):
        """
        Input format:
        [
            {
                "subject": "...",
                "relation": "...",
                "object": "..."
            }
        ]
        """

        if not isinstance(relations, (list, tuple)):
            return

        for r in relations:
            if not isinstance(r, dict):
                continue

            subject = self._clean(r.get("subject"))
            relation = self._clean(r.get("relation"))
            target = self._clean(r.get("object"))

            if not subject or not relation or not target:
                continue

            # ensure node exists
            if subject not in self._graph:
                if len(self._order) >= self.MAX_NODES:
                    oldest = self._order.pop(0)
                    self._graph.pop(oldest, None)

                self._graph[subject] = []
                self._order.append(subject)

            edges = self._graph[subject]

            # dedup edge
            for e in edges:
                if e["relation"] == relation and e["target"] == target:
                    break
            else:
                # limit edges per node
                if len(edges) >= self.MAX_EDGES_PER_NODE:
                    edges.pop(0)

                edges.append({
                    "relation": relation,
                    "target": target
                })

        try:
            log_info(f"[GRAPH_STORE] nodes={len(self._graph)}")
        except Exception:
            pass

    # --------------------------------------------------
    # QUERY RELATIONS
    # --------------------------------------------------

    def get_relations(self, concept):
        """
        Return all relations for a concept
        """
        concept = self._clean(concept)

        if not concept:
            return []

        return list(self._graph.get(concept, []))

    # --------------------------------------------------
    # MULTI-HOP FETCH (LIGHTWEIGHT)
    # --------------------------------------------------

    def get_related_concepts(self, concept, depth=1):
        """
        Lightweight traversal (bounded)

        depth=1 → direct
        depth=2 → one level expansion
        """

        concept = self._clean(concept)

        if not concept or concept not in self._graph:
            return []

        visited = set()
        results = set()

        def traverse(node, d):
            if d < 0 or node in visited:
                return

            visited.add(node)

            for edge in self._graph.get(node, []):
                target = edge["target"]
                results.add(target)

                if d > 0:
                    traverse(target, d - 1)

        traverse(concept, depth)

        return list(results)

    # --------------------------------------------------
    # SEARCH (FUZZY MATCH)
    # --------------------------------------------------

    def search(self, query):
        """
        simple fuzzy match across concepts
        """

        if not isinstance(query, str):
            query = str(query or "")

        q = query.lower()

        results = []

        for node, edges in self._graph.items():
            if q in node:
                results.append((node, edges))

        return results

    # --------------------------------------------------
    # EXPORT (FOR DEBUG / FUTURE PERSISTENCE)
    # --------------------------------------------------

    def get_all(self):
        return dict(self._graph)

    # --------------------------------------------------
    # INTERNAL HELPERS
    # --------------------------------------------------

    def _clean(self, text):
        if not isinstance(text, str):
            text = str(text or "")

        text = text.strip().lower()

        if len(text) < 2:
            return ""

        return text