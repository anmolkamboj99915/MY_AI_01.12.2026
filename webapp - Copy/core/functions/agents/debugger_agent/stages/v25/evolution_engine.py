from core.functions.logging.logger import log_error


class EvolutionEngine:

    def __init__(self, memory, strategy_memory, fix_tracker):
        self.memory = memory
        self.strategy_memory = strategy_memory
        self.fix_tracker = fix_tracker

    def learn(self, task, result):
        try:
            if not isinstance(result, dict):
                return

            errors = result.get("issues", [])
            fixes = result.get("fixes", [])

            success = self._is_success(errors)

            self._store_errors(errors)
            self._track_fixes(errors, fixes, success)
            self._update_strategy(task, fixes, success)

        except Exception as e:
            log_error(f"[STAGE25] Evolution learn failed → {e}")

    def _is_success(self, errors):
        try:
            return not errors or len(errors) == 0
        except Exception:
            return False

    def _store_errors(self, errors):
        try:
            if not isinstance(errors, list):
                return

            for err in errors[:20]:
                if not isinstance(err, dict):
                    continue

                msg = err.get("message")
                if isinstance(msg, str) and msg.strip():
                    if hasattr(self.memory, "store"):
                        self.memory.store(msg, None)

        except Exception:
            pass

    def _track_fixes(self, errors, fixes, success):
        try:
            if hasattr(self.fix_tracker, "record"):
                self.fix_tracker.record(
                    errors if isinstance(errors, list) else [],
                    fixes if isinstance(fixes, list) else [],
                    success=success
                )
        except Exception:
            pass

    def _update_strategy(self, task, fixes, success):
        try:
            if not hasattr(self.strategy_memory, "store"):
                return

            strategy_tag = self._derive_strategy_tag(task, success)

            if strategy_tag:
                self.strategy_memory.store(strategy_tag, fixes)

        except Exception:
            pass

    def _derive_strategy_tag(self, task, success):
        try:
            task_type = None

            if isinstance(task, dict):
                task_type = task.get("type")

            if success:
                return f"success::{task_type or 'general'}"

            return f"failure::{task_type or 'general'}"

        except Exception:
            return None