from core.functions.logging.logger import log_info, log_error


class Prioritizer:
    """
    Stage-6 Prioritizer

    Purpose:
    - Rank goals and tasks by importance
    - Prevent system overload
    - Ensure critical work happens first

    Works for:
    - goals (from GoalEngine)
    - tasks (from TaskPlanner)
    """

    def __init__(self):
        # priority weights (higher = more important)
        self._priority_weights = {
            "high": 3,
            "medium": 2,
            "low": 1
        }

    # ---------------------------
    # SAFETY HELPERS
    # ---------------------------

    def _safe_list(self, data):
        if isinstance(data, (list, tuple, set)):
            return list(data)
        return []

    def _safe_dict(self, data):
        return data if isinstance(data, dict) else {}

    def _safe_str(self, value):
        try:
            return str(value or "").strip().lower()
        except Exception:
            return ""

    # ---------------------------
    # MAIN ENTRY
    # ---------------------------

    def rank(self, items):
        """
        Sort goals/tasks by priority
        """

        try:
            items = self._safe_list(items)

            if not items:
                return []

            scored = []

            for item in items:
                item = self._safe_dict(item)

                priority = self._safe_str(item.get("priority"))

                score = self._priority_weights.get(priority, 1)

                # boost based on type
                score += self._type_boost(item)

                scored.append((score, item))

            # sort descending
            scored.sort(key=lambda x: x[0], reverse=True)

            ranked = [item for _, item in scored]

            log_info(f"[PRIORITIZER] Ranked → {len(ranked)} items")

            return ranked

        except Exception as e:
            log_error(f"[PRIORITIZER] Ranking failed → {e}")
            return items if isinstance(items, list) else []

    # ---------------------------
    # TYPE BOOST LOGIC
    # ---------------------------

    def _type_boost(self, item):
        """
        Add importance based on item type
        """

        try:
            item_type = self._safe_str(item.get("type"))

            # Goal-level boosts
            if item_type == "generate_missing_files":
                return 3

            if item_type == "improve_structure":
                return 2

            if item_type == "expand_features":
                return 1

            if item_type == "refactor_project":
                return 0

            # Task-level boosts
            if item_type == "generate_file":
                return 2

            return 0

        except Exception:
            return 0

    # ---------------------------
    # FILTER (OPTIONAL CONTROL)
    # ---------------------------

    def filter(self, items, limit=5):
        """
        Limit number of items processed
        """

        try:
            items = self._safe_list(items)

            if not items:
                return []

            return items[:max(int(limit), 1)]

        except Exception:
            return []

    # ---------------------------
    # DEBUG
    # ---------------------------

    def explain(self, items):
        """
        Debug helper to see ranking logic
        """

        try:
            items = self._safe_list(items)

            explanation = []

            for item in items:
                item = self._safe_dict(item)

                priority = self._safe_str(item.get("priority"))
                base = self._priority_weights.get(priority, 1)
                boost = self._type_boost(item)

                explanation.append({
                    "type": item.get("type"),
                    "priority": priority,
                    "base_score": base,
                    "boost": boost,
                    "final_score": base + boost
                })

            return explanation

        except Exception:
            return []