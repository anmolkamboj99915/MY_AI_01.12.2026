from core.logger import log_info


class Agent:
    """
    PURPOSE:
    - Decide WHAT to fix first
    - Decide HOW to fix
    - Control execution strategy
    """

    def __init__(self):
        self.history = []
        self.mode = "balanced"
        self.batch_size = 3
        self.fail_count = 0
        self.success_count = 0

    def plan(self, issues: list) -> list:
        """
        Create execution plan
        """

        if not issues:
            return []

        # prioritize critical issues first
        priority_order = {
            "syntax": 1,
            "runtime": 2,
            "type": 3,
            "security": 4,
            "logic_check": 5,
            "lint": 6
        }

        sorted_issues = sorted(
            issues,
            key=lambda x: priority_order.get(x.get("type", ""), 10)
        )

        plan = []

        for issue in sorted_issues:
            plan.append({
                "action": "fix",
                "issue": issue
            })

        log_info(f"[AGENT] Plan created with {len(plan)} steps")

        return plan

    def select_batch(self, plan: list, step: int = None) -> list:
        try:
            size = self.batch_size if step is None else step
            return plan[:max(1, size)]
        except Exception:
            return plan[:1]

    def evaluate(self, before_code: str, after_code: str) -> bool:
        """
        Decide if change is useful
        """
        changed = before_code != after_code

        if changed:
            self.success_count += 1
            self.fail_count = 0
        else:
            self.fail_count += 1
            self.success_count = 0

        # 🧠 adapt strategy
        self._adjust_strategy()

        return changed
    
    def _adjust_strategy(self):
        """
        Adaptive behavior based on performance
        """

        # 🔻 too many failures → go safe
        if self.fail_count >= 2:
            self.mode = "safe"
            self.batch_size = 1

        # 🔺 consistent success → go aggressive
        elif self.success_count >= 2:
            self.mode = "aggressive"
            self.batch_size = min(5, self.batch_size + 1)

        else:
            self.mode = "balanced"

        log_info(f"[AGENT] Mode: {self.mode} | Batch size: {self.batch_size}")