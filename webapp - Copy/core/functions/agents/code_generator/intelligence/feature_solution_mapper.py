from core.functions.logging.logger import log_info, log_error

try:
    from .learning_cluster_engine import LearningClusterEngine
except Exception:
    LearningClusterEngine = None


class FeatureSolutionMapper:
    """
    Stage-8: Feature → Solution Mapper

    PURPOSE:
    - Convert features into proven implementation strategies
    - Reuse best patterns across projects
    - Guide generation BEFORE code is written

    DESIGN:
    - Uses clustered learnings (compressed intelligence)
    - Matches features → relevant clusters
    - Produces structured solution hints
    """

    def __init__(self):
        try:
            self.cluster_engine = LearningClusterEngine() if LearningClusterEngine else None
        except Exception as e:
            log_error(f"[FSM] Cluster engine init failed → {e}")
            self.cluster_engine = None

    # -----------------------------
    # HELPERS
    # -----------------------------

    def _safe_list(self, data):
        if isinstance(data, (list, tuple, set)):
            return list(data)
        return []

    def _normalize(self, items):
        return [
            str(i).lower().strip()
            for i in items
            if isinstance(i, str) and i.strip()
        ]

    # -----------------------------
    # CORE MAPPING
    # -----------------------------

    def map_features_to_solutions(self, features=None, limit=5):
        """
        Returns structured solution hints based on features
        """
        if not self.cluster_engine:
            log_error("[FSM] Cluster engine unavailable")
            return []

        try:
            features = self._normalize(features or [])
            if not features:
                return []

            safe_limit = limit if isinstance(limit, int) and limit > 0 else 5
            clusters = self.cluster_engine.get_top_clusters(limit=safe_limit * 4)

            if not isinstance(clusters, list):
                log_error("[FSM] Invalid clusters returned")
                return []

            matched = []

            for cluster in clusters:
                if not isinstance(cluster, dict):
                    continue

                if "keywords" not in cluster or "examples" not in cluster:
                    continue
                keywords = self._safe_list(cluster.get("keywords"))
                examples = [
                    e for e in self._safe_list(cluster.get("examples"))
                    if isinstance(e, str) and e.strip()
                ]

                if not keywords:
                    continue

                # match if any feature overlaps keyword space
                keywords_lower = [
                    k.lower().strip() for k in keywords
                    if isinstance(k, str) and k.strip()
                ]

                if any(
                    len(f) > 2 and len(k) > 2 and (f in k or k in f)
                    for f in features
                    for k in keywords_lower
                ):
                    size = cluster.get("size", 0)
                    try:
                        size = float(size)
                    except Exception:
                        size = 0

                    matched.append({
                        "relevance": size,
                        "keywords": keywords[:5],
                        "examples": examples[:3]
                    })

            # sort by relevance
            matched = sorted(
                matched,
                key=lambda x: x.get("relevance", 0),
                reverse=True
            )

            limit = limit if isinstance(limit, int) and limit > 0 else 5
            return matched[:limit]

        except Exception as e:
            log_error(f"[FSM] Mapping failed → {e}")
            return []

    # -----------------------------
    # BUILD CONTEXT BLOCK
    # -----------------------------

    def build_solution_context(self, features=None):
        """
        Build solution guidance block for prompt
        """
        try:
            mappings = self.map_features_to_solutions(features)

            if not mappings:
                return ""

            blocks = []

            for m in mappings[:5]:
                examples = m.get("examples", [])
                keywords = [
                    str(k) for k in m.get("keywords", [])
                    if isinstance(k, str) and k.strip()
                ]

                example_text = "\n".join(f"- {e}" for e in examples if e)

                block = f"""
REUSABLE SOLUTION PATTERN:
Keywords: {", ".join(keywords)}

Examples:
{example_text}
""".strip()

                blocks.append(block)

            combined = "\n\n".join(blocks)

            log_info("[FSM] Solution context built")

            return combined

        except Exception as e:
            log_error(f"[FSM] Context build failed → {e}")
            return ""

    # -----------------------------
    # QUICK SIGNALS
    # -----------------------------

    def get_solution_signals(self, features=None):
        """
        Lightweight signals for decision systems
        """
        try:
            mappings = self.map_features_to_solutions(features, limit=3)

            return {
                "has_solutions": len(mappings) > 0,
                "solution_density": len(mappings),
                "strong_match": len(mappings) >= 2
            }

        except Exception as e:
            log_error(f"[FSM] Signals failed → {e}")
            return {
                "has_solutions": False,
                "solution_density": 0,
                "strong_match": False
            }
            