class EvolutionController:
    """
    Controls system evolution safely.

    Responsibilities:
    - decide when to learn
    - prevent bad learning
    - control retry behavior
    """

    MAX_MEMORY = 5000
    MIN_CHANGE_THRESHOLD = 1

    # ---------------- LEARNING CONTROL ----------------

    def should_learn(self, diff_result, test_result):
        """
        Learn ONLY if:
        - actual change happened
        - tests passed
        """

        if not isinstance(diff_result, dict):
            return False

        if not isinstance(test_result, dict):
            return False

        if not diff_result.get("changed"):
            return False

        change_size = diff_result.get("change_size", 0)
        if not isinstance(change_size, int):
            return False

        if change_size < self.MIN_CHANGE_THRESHOLD:
            return False

        if not test_result.get("success"):
            return False

        return True

    # ---------------- RETRY CONTROL ----------------

    def should_retry(self, iteration, max_iterations):
        """
        Prevent infinite loops
        """
        try:
            if not isinstance(iteration, int):
                return False
            if not isinstance(max_iterations, int):
                return False

            return iteration < max_iterations

        except Exception:
            return False

    # ---------------- MEMORY CONTROL ----------------

    def trim_memory(self, memory_list):
        """
        Enforce memory size limits
        """
        if not isinstance(memory_list, list):
            return []

        if len(memory_list) <= self.MAX_MEMORY:
            return memory_list

        return memory_list[-self.MAX_MEMORY:]

    # ---------------- SAFETY CHECK ----------------

    def is_safe_to_apply(self, diff_result):
        """
        Extra safeguard before accepting a fix
        """
        if not isinstance(diff_result, dict):
            return False

        if not diff_result.get("changed"):
            return False

        change_size = diff_result.get("change_size", 0)

        # prevent extreme changes (possible corruption)
        if isinstance(change_size, int) and change_size > 500:
            return False

        return True