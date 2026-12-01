from core.functions.logging.logger import log_error

class SelfEvolver:
    """
    Learns from generation history and improves future strategies
    """

    def __init__(self):
        pass

    def analyze_results(self, results):
        try:
            if not isinstance(results, dict):
                return []

            improvements = []

            for file, code in results.items():
                if not code:
                    improvements.append(f"fix_generation:{file}")
                elif len(code) < 50:
                    improvements.append(f"expand_logic:{file}")

            return improvements[:10]

        except Exception as e:
            log_error(f"[SELF_EVOLVER] Analyze failed → {e}")
            return []

    def build_strategy(self, improvements):
        try:
            if not improvements:
                return {}

            strategy = {
                "order": ["fix_phase", "improvement_phase"],
                "fix_phase": [],
                "improvement_phase": []
            }

            for item in improvements:
                if ":" in item:
                    action, file = item.split(":", 1)
                else:
                    continue

                if action == "fix_generation":
                    strategy["fix_phase"].append(f"fix {file}")
                elif action == "expand_logic":
                    strategy["improvement_phase"].append(f"enhance {file}")

            return strategy

        except Exception as e:
            log_error(f"[SELF_EVOLVER] Strategy build failed → {e}")
            return {}