from core.functions.logging.logger import log_error


class StrategyEvolver:

    def __init__(self):
        self.history = {}
        self.max_strategies = 500

    def update(self, strategy, success):
        try:
            if not strategy:
                return

            record = self.history.setdefault(
                strategy,
                {"success": 0, "fail": 0}
            )

            if success:
                record["success"] += 1
            else:
                record["fail"] += 1

            self._trim()

        except Exception:
            pass

    def get_weights(self):
        try:
            weights = {}

            for strategy, data in self.history.items():
                total = data["success"] + data["fail"]

                if total == 0:
                    weights[strategy] = 0.5
                    continue

                success_rate = data["success"] / total

                if total < 3:
                    weights[strategy] = 0.5
                else:
                    weights[strategy] = self._scale(success_rate)

            return weights

        except Exception as e:
            log_error(f"[STAGE25] Strategy weight calc failed → {e}")
            return {}

    def evolve(self):
        try:
            weights = self.get_weights()
            signals = []

            for strategy, weight in weights.items():

                if weight > 0.8:
                    signals.append({
                        "strategy": strategy,
                        "action": "promote",
                        "weight": weight
                    })

                elif weight < 0.3:
                    signals.append({
                        "strategy": strategy,
                        "action": "demote",
                        "weight": weight
                    })

            return signals

        except Exception as e:
            log_error(f"[STAGE25] Strategy evolution failed → {e}")
            return []

    def _scale(self, success_rate):
        try:
            return min(max(success_rate, 0.1), 0.9)
        except Exception:
            return 0.5

    def _trim(self):
        try:
            if len(self.history) <= self.max_strategies:
                return

            items = list(self.history.items())
            items.sort(key=lambda x: x[1]["success"] + x[1]["fail"])

            remove_count = int(len(items) * 0.25)

            for i in range(remove_count):
                self.history.pop(items[i][0], None)

        except Exception:
            pass