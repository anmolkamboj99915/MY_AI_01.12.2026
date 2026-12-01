
from core.functions.agents.fixer_agent.safety_guard import SafetyGuard
from core.functions.agents.fixer_agent.conflict_resolver import ConflictResolver
from core.functions.agents.fixer_agent.diff_tracker import DiffTracker
from core.functions.agents.fixer_agent.success_tracker import SuccessTracker
from core.functions.agents.fixer_agent.fix_deduplicator import FixDeduplicator
from core.functions.agents.fixer_agent.memory_adapter import MemoryAdapter

# 🔹 expected existing
from core.functions.agents.fixer_agent.patch_engine import PatchEngine


class FixEngine:
    """
    Core execution engine for applying fixes.

    Flow:
    - filter unsafe fixes
    - remove duplicates
    - resolve conflicts
    - apply fixes sequentially
    - track diff + success
    - store memory
    """

    MAX_FIXES = 50  # 🔒 safety cap

    def __init__(self):
        self.safety = SafetyGuard()
        self.resolver = ConflictResolver()
        self.diff = DiffTracker()
        self.tracker = SuccessTracker()
        self.dedup = FixDeduplicator()
        self.memory = MemoryAdapter()
        self.patch = PatchEngine()

    # --------------------------------------------------

    def execute(self, code, fixes, error_context):
        """
        :param code: original code string
        :param fixes: list of structured fixes
        :param error_context: str
        :return: dict result
        """

        if not isinstance(code, str):
            code = str(code or "")

        if not isinstance(fixes, list):
            fixes = []

        error_context = str(error_context or "")

        original_code = code
        applied = []
        skipped = []

        try:
            # 🔹 1. SAFETY FILTER
            safe_fixes = [
                f for f in fixes
                if self.safety.is_safe(f)
            ]

            # 🔹 2. DEDUPLICATION (LOOP PROTECTION)
            safe_fixes = self.dedup.filter(safe_fixes, error_context)

            # 🔹 3. CONFLICT RESOLUTION
            ordered_fixes = self.resolver.resolve(safe_fixes)

            # 🔒 CAP
            ordered_fixes = ordered_fixes[:self.MAX_FIXES]

            # 🔹 4. APPLY FIXES
            for fix in ordered_fixes:
                try:
                    before = code

                    updated = self.patch.apply(code, fix)

                    if not isinstance(updated, str):
                        skipped.append(fix)
                        continue

                    # 🔹 DIFF CHECK
                    diff_result = self.diff.track(before, updated)

                    success = self.tracker.evaluate(diff_result)

                    # 🔹 RECORD MEMORY
                    self.memory.record(error_context, fix, diff_result)

                    # 🔹 RECORD DEDUP
                    self.dedup.record(fix, error_context)

                    if success:
                        code = updated
                        applied.append(fix)
                    else:
                        skipped.append(fix)

                except Exception:
                    skipped.append(fix)

            # 🔹 FINAL DIFF
            final_diff = self.diff.track(original_code, code)

            return {
                "updated_code": code,
                "applied_fixes": applied,
                "skipped_fixes": skipped,
                "diff": final_diff,
                "success": self.tracker.evaluate(final_diff)
            }

        except Exception:
            return {
                "updated_code": original_code,
                "applied_fixes": [],
                "skipped_fixes": fixes,
                "diff": {},
                "success": False
            }