import random


class ExplorationController:
    """
    Controls exploration vs exploitation.
    """

    MIN_EXPLORE_RATE = 0.1
    MAX_EXPLORE_RATE = 0.5

    def __init__(self):
        self.success_count = 0
        self.failure_count = 0
        self.explore_rate = 0.3

    def record(self, success):
        try:
            if success:
                self.success_count += 1
                self._adjust(down=True)
            else:
                self.failure_count += 1
                self._adjust(down=False)
        except Exception:
            pass

    def should_explore(self):
        try:
            bias = 0

            total = self.success_count + self.failure_count
            if total > 0:
                failure_ratio = self.failure_count / total
                bias = failure_ratio * 0.2

            rate = min(self.MAX_EXPLORE_RATE, self.explore_rate + bias)

            return random.random() < rate

        except Exception:
            return False

    def split(self, items):
        if not isinstance(items, list):
            return [], []

        try:
            if len(items) == 1:
                return items, items

            shuffled = items[:]
            random.shuffle(shuffled)  # 🔒 restore randomness

            pivot = int(len(items) * (1 - self.explore_rate))

            # 🔒 allow full exploitation when rate is very low
            if pivot <= 0:
                pivot = 1
            elif pivot >= len(shuffled):
                pivot = len(shuffled)

            exploit = shuffled[:pivot]
            explore = shuffled[pivot:]

            return exploit, explore

        except Exception:
            return items, []

    def _adjust(self, down=True):
        try:
            center = 0.3

            if down:
                self.explore_rate = max(
                    self.MIN_EXPLORE_RATE,
                    self.explore_rate - 0.05
                )
            else:
                self.explore_rate = min(
                    self.MAX_EXPLORE_RATE,
                    self.explore_rate + 0.05
                )

            self.explore_rate += (center - self.explore_rate) * 0.1

        except Exception:
            pass

    def stats(self):
        return {
            "success": self.success_count,
            "failure": self.failure_count,
            "explore_rate": round(self.explore_rate, 3)
        }