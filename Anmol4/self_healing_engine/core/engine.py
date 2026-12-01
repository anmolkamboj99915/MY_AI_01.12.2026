from stages.analyzer import Analyzer
from stages.fixer import Fixer
from stages.tester import Tester
from stages.validator import Validator
from stages.formatter import Formatter

from core.patch_applier import PatchApplier
from memory.history_store import HistoryStore
from core.ast_applier import ASTApplier
from core.rollback_manager import RollbackManager
from core.task_planner import TaskPlanner
from core.strategy_engine import StrategyEngine
from core.scorer import Scorer



class SelfHealingEngine:
    """
    PURPOSE:
    - Orchestrate all stages
    - Maintain code state
    - Ensure structured stage communication

    CONTRACT (used by LoopController):
    - analyze()
    - fix()
    - apply()
    - test()
    - validate()
    - get_final_code()
    """

    def __init__(self, code: str, ai_router):
        self.code = code

        # 🧠 Stages
        self.analyzer = Analyzer()
        self.fixer = Fixer(ai_router)
        self.tester = Tester()
        self.validator = Validator()
        self.formatter = Formatter()

        # 🩹 Core tools
        self.applier = ASTApplier()
        self.history = HistoryStore()
        # 🧠 Intelligence layer
        self.rollback = RollbackManager()
        self.planner = TaskPlanner()
        self.strategy = StrategyEngine()
        self.last_issues = []
        self.scorer = Scorer()
        
    # ------------------ STAGE METHODS ------------------ #

    def analyze(self):
        """Return deduplicated and prioritized issues found in the current code."""
        from core.error_cluster import ErrorCluster
        from core.prioritizer import Prioritizer

        issues = self.analyzer.run(self.code)

        # ✅ remove duplicates (root-cause clustering)
        issues = ErrorCluster().cluster(issues)

        # ✅ apply priority (fix critical first)
        issues = Prioritizer().sort(issues)

        return issues

    def fix(self, issues):
        """Plan work for the issues and ask the fixer to produce patches."""
        # 🧠 plan tasks
        tasks = self.planner.plan(issues)

        # 🧠 choose strategy
        strategy = self.strategy.choose(tasks)

        # ✅ pass strategy context (future-safe, no break)
        self.last_issues = issues
        return self.fixer.run(self.code, issues)

    def apply(self, patches):
        """Apply acceptable patches and update the engine's current code."""
        # ✅ FIX 1: empty patches should be treated as failure
        self.rollback.save(self.code)
        
        if not patches:
            return None
        


        # Try structured AST patches before textual fallback; both can return no change.
        result = self.applier.apply(self.code, patches)

        # 🔥 CRITICAL FIX: detect no-op from AST
        if result is None or result.strip() == self.code.strip():
            result = PatchApplier().apply(self.code, patches)

        if result is None:
            return None

        # 🧠 NEW: patch scoring (CRITICAL GUARD)
        score = self.scorer.score_patch(self.code, result, self.last_issues)

        if score < 40:
            return None  # reject low-quality patch

        # ✅ FIX 2: validate syntax BEFORE any comparison
        import ast
        try:
            ast.parse(result)
        except Exception:
            return result  # allow patch, let tester/validator decide

        # ✅ detect no-op patch
        if result.strip() == self.code.strip():
            return None

        old_code = self.code
        self.code = result

        # ✅ Save ONLY valid applied patches
        self.history.save({
            "before": old_code,
            "patches": patches
        })

        return result

    
    def test(self):
        """Run tests and restore the previous source when the result is an error."""
        result = self.tester.run(self.code)

        # 🔥 rollback + learning on failure
        if result.get("status") == "error":
            failed_code = self.code

            previous = self.rollback.rollback()

            if previous:
                self.code = previous

                try:
                    history = self.history.load()
                    last_entry = history[-1] if history else {}

                    patches = last_entry.get("patches", [])

                    if patches:
                        # 🧠 record failure
                        self.fixer.record_failure(
                            issues=self.last_issues,
                            patches=patches
                        )

                except Exception:
                    pass

        return result

    def validate(self):
        """Validate the current source with the configured validator."""
        return self.validator.run(self.code)

    # ------------------ FINAL OUTPUT ------------------ #

    def get_final_code(self):
        """Return formatted source, falling back to the current source on error."""
        try:
            return self.formatter.run(self.code)
        except Exception:
            return self.code