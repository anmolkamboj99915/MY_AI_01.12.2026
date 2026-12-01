from core.functions.logging.logger import log_info, log_error

try:
    from ..intelligence.learning_cluster_engine import LearningClusterEngine
except Exception:
    LearningClusterEngine = None

try:
    from ..intelligence.cross_project_intelligence import CrossProjectIntelligence
except Exception:
    CrossProjectIntelligence = None


class FeatureDiscoveryEngine:
    """
    Stage-9: Feature Discovery Engine

    PURPOSE:
    - Discover missing or valuable features
    - Suggest what system should build next
    - Drive creative evolution

    DESIGN:
    - Based on learning clusters + global intelligence
    - Safe, non-aggressive suggestions
    - No external dependencies
    """

    def __init__(self):
        try:
            self.cluster_engine = LearningClusterEngine() if LearningClusterEngine else None
        except Exception:
            self.cluster_engine = None

        try:
            self.cpi = CrossProjectIntelligence() if CrossProjectIntelligence else None
        except Exception:
            self.cpi = None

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
    # CORE DISCOVERY
    # -----------------------------

    def discover_features(self, current_features=None, limit=5):
        """
        Identify potential new features based on intelligence
        """
        try:
            current_features = self._normalize(current_features or [])

            discovered = []

            # -----------------------------
            # FROM CLUSTERS
            # -----------------------------
            if self.cluster_engine:
                clusters = self.cluster_engine.get_top_clusters(limit=10)

                for cluster in clusters:
                    if not isinstance(cluster, dict):
                        continue

                    keywords = self._safe_list(cluster.get("keywords"))

                    for kw in keywords:
                        if kw not in current_features:
                            discovered.append({
                                "feature": kw,
                                "source": "cluster",
                                "confidence": cluster.get("size", 0)
                            })

            # -----------------------------
            # FROM GLOBAL PATTERNS
            # -----------------------------
            if self.cpi:
                patterns = self.cpi.get_global_patterns(limit=20)

                for p in patterns:
                    words = str(p).lower().split()

                    for w in words:
                        if len(w) > 4 and w not in current_features:
                            discovered.append({
                                "feature": w,
                                "source": "pattern",
                                "confidence": 1
                            })

            # -----------------------------
            # CLEAN + RANK
            # -----------------------------
            ranked = self._rank_features(discovered)

            return ranked[:limit]

        except Exception as e:
            log_error(f"[DISCOVERY] Feature discovery failed → {e}")
            return []

    # -----------------------------
    # RANKING
    # -----------------------------

    def _rank_features(self, items):
        """
        Deduplicate + rank by confidence
        """
        try:
            scores = {}

            for item in items:
                feature = item.get("feature")
                confidence = item.get("confidence", 0)

                if not feature:
                    continue

                scores[feature] = scores.get(feature, 0) + confidence

            ranked = sorted(
                [{"feature": k, "score": v} for k, v in scores.items()],
                key=lambda x: x["score"],
                reverse=True
            )

            return ranked

        except Exception as e:
            log_error(f"[DISCOVERY] Ranking failed → {e}")
            return []

    # -----------------------------
    # BUILD CONTEXT
    # -----------------------------

    def build_discovery_context(self, current_features=None):
        """
        Build prompt block suggesting new features
        """
        try:
            features = self.discover_features(current_features)

            if not features:
                return ""

            lines = [
                f"- {f['feature']} (score: {f['score']})"
                for f in features
            ]

            block = f"""
POTENTIAL NEW FEATURES TO CONSIDER:
{chr(10).join(lines)}

- Consider expanding system with these capabilities
- Prioritize based on relevance
""".strip()

            log_info("[DISCOVERY] Feature suggestions built")

            return block

        except Exception as e:
            log_error(f"[DISCOVERY] Context build failed → {e}")
            return ""