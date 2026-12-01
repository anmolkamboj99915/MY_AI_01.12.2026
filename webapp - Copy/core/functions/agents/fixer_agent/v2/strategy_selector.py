class StrategySelector:
    """
    Runs multiple fixing strategies and selects the best result.

    Purpose:
    - avoid single-path failure
    - explore multiple fix directions
    - choose highest-quality outcome

    Strategies:
    - conservative → minimal safe changes
    - aggressive → larger transformations
    - minimal → smallest possible diff
    """

    STRATEGIES = ["conservative", "aggressive", "minimal"]

    def select(self, base_code, fixes, executor):
        """
        :param base_code: original code
        :param fixes: list of structured fixes
        :param executor: function(strategy, code, fixes) -> updated_code
        :return: best_code
        """

        if not isinstance(base_code, str):
            base_code = str(base_code or "")

        if not isinstance(fixes, list):
            fixes = []

        results = []

        for strategy in self.STRATEGIES:
            try:
                candidate = executor(strategy, base_code, fixes)

                if not isinstance(candidate, str):
                    continue

                score = self._score(base_code, candidate, strategy)

                results.append({
                    "strategy": strategy,
                    "code": candidate,
                    "score": score
                })

            except Exception:
                continue

        if not results:
            return base_code

        # pick best scoring result
        best = max(results, key=lambda x: x["score"])
        return best.get("code", base_code)

    def _score(self, before, after, strategy):
        """
        Heuristic scoring to compare strategies
        """

        try:
            score = 0

            if before != after:
                score += 20
            else:
                return 0

            size_diff = abs(len(after) - len(before))

            if strategy == "minimal":
                # prefer smaller diffs
                score += max(0, 10 - size_diff // 50)

            elif strategy == "conservative":
                # balanced approach
                score += 10

            elif strategy == "aggressive":
                # allow bigger changes but penalize extremes
                if size_diff > len(before) * 2:
                    score -= 10
                else:
                    score += 8

            # syntax validation bonus
            if self._is_valid(after):
                score += 15
            else:
                score -= 20

            return score

        except Exception:
            return 0

    def _is_valid(self, code):
        """
        Basic syntax validation
        """
        try:
            compile(code, "<strategy_selector>", "exec")
            return True
        except Exception:
            return False