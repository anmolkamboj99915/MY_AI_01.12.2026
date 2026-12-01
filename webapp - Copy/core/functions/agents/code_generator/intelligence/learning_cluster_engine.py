import re

from core.functions.logging.logger import log_info, log_error

try:
    from .global_learning_registry import GlobalLearningRegistry
except Exception:
    GlobalLearningRegistry = None


class LearningClusterEngine:
    """
    Stage-8: Learning Cluster Engine

    PURPOSE:
    - Group similar learning items across projects
    - Reduce noise (duplicate / similar patterns)
    - Identify dominant patterns & mistakes

    DESIGN:
    - No ML (deterministic clustering)
    - Keyword + similarity based grouping
    - Fast + safe
    """

    def __init__(self):
        try:
            self.registry = GlobalLearningRegistry() if GlobalLearningRegistry else None
        except Exception as e:
            log_error(f"[CLUSTER] Registry init failed → {e}")
            self.registry = None

    # -----------------------------
    # HELPERS
    # -----------------------------

    def _safe_list(self, data):
        if isinstance(data, (list, tuple, set)):
            return list(data)
        return []

    def _normalize_text(self, text):
        if not isinstance(text, str):
            return ""
        text = text.lower()[:10000]
        text = re.sub(r'[^a-z0-9\s]', ' ', text)
        return " ".join(text.split())

    def _extract_keywords(self, text):
        words = self._normalize_text(text).split()
        return set(w for w in words if len(w) > 2)

    def _similarity(self, a, b):
        safe_a = set()
        if isinstance(a, (list, tuple, set)):
            for x in a:
                try:
                    safe_a.add(str(x))
                except Exception:
                    continue

        safe_b = set()
        if isinstance(b, (list, tuple, set)):
            for x in b:
                try:
                    safe_b.add(str(x))
                except Exception:
                    continue

        a = safe_a
        b = safe_b
        """
        Jaccard similarity
        """
        if not a or not b:
            return 0.0
        inter = len(a & b)
        union = len(a | b)
        return inter / union if union else 0.0

    # -----------------------------
    # CLUSTER CORE
    # -----------------------------

    def cluster_learnings(self, limit=200):
        """
        Returns clusters of similar learning items
        """
        if not self.registry:
            return []

        try:
            data = self.registry.fetch(limit=limit)
            data = self._safe_list(data)
            data = data[:300]

            clusters = [] 

            for item in data:
                if not isinstance(item, dict):
                    continue

                content = str(item.get("content") or "").strip()
                ltype = str(item.get("type") or "").lower()

                if not content:
                    continue

                keywords = self._extract_keywords(content)
                if not keywords:
                    continue

                placed = False

                for i, cluster in enumerate(clusters):
                    existing_keywords = {
                        str(k).lower().strip()
                        for k in (cluster.get("keywords") or [])
                        if isinstance(k, str) and k.strip()
                    }
                    cluster["keywords"] = existing_keywords
                    if not isinstance(existing_keywords, set):
                        existing_keywords = set()
                        cluster["keywords"] = existing_keywords

                    sim = self._similarity(keywords, existing_keywords)

                    threshold = 0.6 if len(keywords) > 5 else 0.4
                    if sim >= threshold:
                        if not isinstance(cluster.get("items"), list):
                            cluster["items"] = []
                        cluster["items"].append(item)
                        existing = cluster.get("keywords")
                        if not isinstance(existing, set):
                            safe_existing = set()
                            if isinstance(existing, (list, tuple, set)):
                                for x in existing:
                                    try:
                                        safe_existing.add(str(x).lower().strip())
                                    except Exception:
                                        continue
                            existing = safe_existing

                        cluster["keywords"] = {
                            str(k).lower().strip()
                            for k in existing.union(keywords)
                            if isinstance(k, str) and k.strip()
                        }
                        existing_types = cluster.get("types")
                        if not isinstance(existing_types, set):
                            existing_types = set(
                                str(x) for x in (existing_types if isinstance(existing_types, (list, tuple, set)) else [])
                                if x is not None
                            )
                        cluster["types"] = existing_types
                        cluster["types"].add(str(ltype))
                        placed = True
                        break

                if not placed:
                    clusters.append({
                        "items": [item],
                        "keywords": set(keywords),
                        "types": {str(ltype)}
                    })


            return self._format_clusters(clusters)

        except Exception as e:
            log_error(f"[CLUSTER] Clustering failed → {e}")
            return []

    # -----------------------------
    # FORMAT OUTPUT
    # -----------------------------

    def _format_clusters(self, clusters):
        formatted = []

        for cluster in clusters:
            items = cluster.get("items")
            if not isinstance(items, list):
                items = []
            raw_keywords = cluster.get("keywords")
            if not isinstance(raw_keywords, (set, list, tuple)):
                raw_keywords = []
            keywords = list(raw_keywords)[:10]

            raw_types = cluster.get("types")
            if not isinstance(raw_types, (set, list, tuple)):
                raw_types = []
            types = list(raw_types)

            contents = []
            for item in items[:5]:
                if not isinstance(item, dict):
                    continue
                content = str(item.get("content") or "")
                if content:
                    contents.append(content)

            formatted.append({
                "size": len(items),
                "keywords": keywords,
                "types": types,
                "examples": contents
            })

        # sort by cluster size (important patterns first)
        formatted = sorted(
            formatted,
            key=lambda x: int(x.get("size", 0)) if isinstance(x, dict) and isinstance(x.get("size"), (int, float)) else 0,
            reverse=True
        )

        log_info(f"[CLUSTER] Generated {len(formatted)} clusters")

        return formatted

    # -----------------------------
    # TOP PATTERNS
    # -----------------------------

    def get_top_clusters(self, limit=5):
        try:
            clusters = self.cluster_learnings(limit=300)
            return clusters[:limit]
        except Exception as e:
            log_error(f"[CLUSTER] Top clusters failed → {e}")
            return []