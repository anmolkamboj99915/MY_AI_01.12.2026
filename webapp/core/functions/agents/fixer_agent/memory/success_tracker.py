class SuccessTracker:
    """
    Tracks whether applied fixes actually succeeded.

    Determines:
    - success (fix changed code meaningfully)
    - failure (no change or likely ineffective)
    """

    MIN_CHANGE_THRESHOLD = 1  # minimum line changes

    def evaluate(self, diff_result):
        """
        :param diff_result: output from DiffTracker.track()
        :return: bool (success or not)
        """

        if not isinstance(diff_result, dict):
            return False

        # 🔧 support both keys (DiffTracker alignment)
        changed = diff_result.get("changed") or diff_result.get("is_changed")

        change_size = diff_result.get("change_size", 0)
        lines_changed = diff_result.get("lines_changed", change_size)

        # ---------------- BASIC CHECK ----------------

        if not changed:
            return False

        if not isinstance(lines_changed, int):
            return False

        if lines_changed < self.MIN_CHANGE_THRESHOLD:
            return False

        # 🔧 avoid false positives (tiny/no-op edits)
        if lines_changed == 0 and change_size == 0:
            return False

        return True

    def score(self, diff_result):
        """
        Optional scoring (used by learning / ranking layers)
        """

        if not isinstance(diff_result, dict):
            return 0

        # 🔧 prefer line-based signal
        lines_changed = diff_result.get("lines_changed")
        change_size = diff_result.get("change_size", 0)

        if not isinstance(lines_changed, int):
            lines_changed = change_size if isinstance(change_size, int) else 0

        if lines_changed <= 0:
            return 0

        # 🔧 improved scoring curve (aligned with simulator + pipeline)
        if lines_changed < 3:
            return 40
        elif lines_changed < 10:
            return 60
        elif lines_changed < 30:
            return 80
        else:
            return 95