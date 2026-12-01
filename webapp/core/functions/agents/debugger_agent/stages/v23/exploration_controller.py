import random


class ExplorationController:
    """
    Stage-23: Exploration Controller

    Prevents the debugger from getting stuck in repetitive fix patterns
    by occasionally exploring alternative fixes.

    Strategy:
    - Mostly follow best-ranked fixes (exploitation)
    - Sometimes reshuffle to try new paths (exploration)
    """

    def __init__(self, exploration_rate=0.2):
        self.exploration_rate = exploration_rate

    def should_explore(self):
        """
        Decide whether to explore alternative fixes
        """
        try:
            return random.random() < self.exploration_rate
        except Exception:
            return False

    def inject_exploration(self, fixes):
        """
        Randomly promote a lower-ranked fix to top position
        to encourage exploration
        """
        try:
            if not fixes or not isinstance(fixes, list):
                return fixes

            if not self.should_explore():
                return fixes

            if len(fixes) <= 1:
                return fixes

            swap_idx = random.randint(1, len(fixes) - 1)

            new_fixes = list(fixes)  # copy

            new_fixes[0], new_fixes[swap_idx] = new_fixes[swap_idx], new_fixes[0]

            return new_fixes

        except Exception:
            return fixes