from .fix_memory import FixMemory
from .success_tracker import SuccessTracker


class MemoryAdapter:
    """
    Bridges FixMemory + SuccessTracker into Fixer workflow.
    """

    def __init__(self):
        self.memory = FixMemory()
        self.tracker = SuccessTracker()

    # ---------------- RETRIEVAL ----------------

    def enrich_fixes(self, error, incoming_fixes):

        if not isinstance(incoming_fixes, list):
            incoming_fixes = []

        error = str(error or "").lower().strip()

        successful = self.memory.get_successful_fixes(error) or []
        failed = set(str(f) for f in (self.memory.get_failed_fixes(error) or []))

        enriched = []

        # historical fixes first
        for fix in successful:
            if str(fix) not in failed:
                enriched.append(fix)

        # incoming fixes
        for fix in incoming_fixes:
            if str(fix) not in failed:
                enriched.append(fix)

        # dedup (STRUCTURE SAFE)
        seen = set()
        unique = []

        for f in enriched:
            try:
                import json
                key = json.dumps(f, sort_keys=True) if isinstance(f, dict) else str(f)
            except Exception:
                key = str(f)

            if key not in seen:
                seen.add(key)
                unique.append(f)

        return unique[:50]

    # ---------------- STORE RESULT ----------------

    def record(self, error, fix, diff_result):
        try:
            success = self.tracker.evaluate(diff_result if isinstance(diff_result, dict) else {})
            self.memory.add(error, str(fix), success)
        except Exception:
            pass