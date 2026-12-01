from core.functions.logging.logger import log_error
from copy import deepcopy

class FixClusterer:
    """
    Stage-13: Fix Clusterer

    Groups similar fixes to:
    - remove redundancy
    - identify unique strategies
    - support better ranking decisions

    Output:
        [
            {
                "cluster_id": int,
                "representative": deepcopy(fix),
                "items": [fix, fix, ...],
                "size": int
            }
        ]
    """

    def cluster(self, fixes):
        try:
            if not isinstance(fixes, list):
                return []

            clusters = []
            cluster_map = {}

            cluster_id = 0

            for fix in fixes:
                if not isinstance(fix, dict):
                    continue

                key = self._build_key(fix)

                if key in cluster_map:
                    cluster_map[key]["items"].append(fix)
                    cluster_map[key]["size"] += 1
                else:
                    cluster = {
                        "cluster_id": cluster_id,
                        "representative": deepcopy(fix),
                        "items": [fix],
                        "size": 1
                    }
                    clusters.append(cluster)
                    cluster_map[key] = cluster
                    cluster_id += 1

            return clusters

        except Exception as e:
            log_error(f"[FIX_CLUSTERER] Failed → {e}")
            return []

    # -------------------------------------------------
    # Key Builder (VERY IMPORTANT)
    # -------------------------------------------------

    def _build_key(self, fix):
        try:
            file_path = str(fix.get("file") or "").lower()
            action = str(fix.get("action") or "").lower()
            fix_code = str(fix.get("fix") or "").lower()

            # normalize code (reduce noise)
            normalized = " ".join(fix_code.split())

            # truncate to avoid huge memory usage
            normalized = normalized[:120]

            return (file_path, action, normalized)

        except Exception:
            return ("unknown", "unknown", "unknown")