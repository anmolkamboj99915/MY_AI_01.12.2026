from core.functions.logging.logger import log_info, log_error


class EvolutionGuard:
    """
    EVOLUTION GUARD

    PURPOSE:
    - Prevent unsafe execution
    - Protect system from instability
    - Enforce safe evolution rules

    DESIGN:
    - Lightweight validation layer
    - Fail-safe (never breaks flow)
    """

    def __init__(self, max_priority=10.0):
        self.max_priority = float(max_priority)

    # =========================
    # MAIN ENTRY
    # =========================

    def validate(self, decision):
        """
        Validate decision before execution
        """
        try:
            if not isinstance(decision, dict):
                return False

            action = str(decision.get("action") or "").strip()
            task = decision.get("task") or {}
            try:
                priority = float(decision.get("priority", 0))
            except Exception:
                priority = 0.0
                decision["priority"] = priority

            # ---- BASIC CHECKS ----
            if not action:
                return self._block("Missing action")

            if not isinstance(task, dict):
                return self._block("Invalid task")

            # ---- PRIORITY LIMIT ----
            if priority > self.max_priority:
                log_info(f"[GUARD] Priority capped → {priority}")
                decision["priority"] = self.max_priority

            # ---- ACTION SAFETY ----
            if self._is_dangerous_action(action):
                return self._block(f"Dangerous action → {action}")

            # ---- TASK VALIDITY ----
            if not self._validate_task(task):
                return self._block("Invalid task structure")

            log_info(f"[GUARD] Approved → {action}")
            return True

        except Exception as e:
            log_error(f"[GUARD] Validation failed → {e}")
            return True  # fail-safe

    # =========================
    # SAFETY RULES
    # =========================

    def _is_dangerous_action(self, action):
        try:
            action = action.lower()

            blocked_keywords = [
                "delete_all",
                "wipe",
                "shutdown",
                "kill",
                "remove_all",
                "overwrite_system"
            ]

            return any(k in action for k in blocked_keywords)

        except Exception:
            return False

    def _validate_task(self, task):
        try:
            ttype = str(task.get("type") or "").strip()
            action = str(task.get("action") or "").strip()

            if not ttype or not action:
                return False

            return True

        except Exception:
            return False

    # =========================
    # BLOCK HANDLER
    # =========================

    def _block(self, reason):
        log_error(f"[GUARD] Blocked → {reason}")
        return False