from .fixer_v3 import FixerV3

# orchestration
from .orchestration.pipeline_orchestrator import PipelineOrchestrator
from .intelligence.decision_engine import DecisionEngine   # ✅ FIXED
from .orchestration.fix_flow_controller import FixFlowController
from .orchestration.observability import Observability

# planning
from ..engine.multi_step_planner import MultiStepPlanner   # ✅ FIXED (not in v3)
from .planning.strategy_tree import StrategyTree
from .planning.exploration_controller import ExplorationController

# intelligence
from ..intelligence.root_cause_extractor import RootCauseExtractor   # ✅ FIXED
from ..intelligence.confidence_engine import ConfidenceEngine        # ✅ FIXED
from .intelligence.retry_intelligence import RetryIntelligence

# learning
from .learning.failure_memory import FailureMemory
from ..memory.reinforcement_engine import ReinforcementEngine        # ✅ FIXED

# execution
from .execution.safe_refactor_engine import SafeRefactorEngine
from ..execution.batch_executor import BatchExecutor                 # ✅ FIXED

# graph
from ..graph.dependency_graph import DependencyGraph                 # ✅ FIXED

# execution
from .execution.parallel_simulator import ParallelSimulator
from .execution.rollback_graph import RollbackGraph
from .execution.impact_analyzer import ImpactAnalyzer

# graph
from ..graph.symbol_table import SymbolTable                         # ✅ FIXED
from ..validation.consistency_validator import ConsistencyValidator  # ✅ FIXED (wrong folder earlier)
from ..validation.contract_validator import ContractValidator        # ✅ FIXED
from ..graph.refactor_planner import RefactorPlanner                 # ✅ FIXED

# validation
from .validation.semantic_diff_engine import SemanticDiffEngine
from ..validation.regression_detector import RegressionDetector      # ✅ FIXED
from .validation.differential_tester import DifferentialTester
from ..validation.runtime_analyzer import RuntimeAnalyzer            # ✅ FIXED
from .validation.smart_test_generator import SmartTestGenerator

# intelligence
from ..intelligence.error_clusterer import ErrorClusterer            # ✅ FIXED
from ..intelligence.fix_deduplicator import FixDeduplicator          # ✅ FIXED
from .intelligence.strategy_learning_engine import StrategyLearningEngine

# learning
from .learning.context_retriever import ContextRetriever
from .learning.pattern_generalizer import PatternGeneralizer

# planning
from .planning.goal_generator import GoalGenerator
from .planning.self_improvement_loop import SelfImprovementLoop

# core required components (external)
from ..execution.patch_engine import PatchEngine
from ..safety.safety_guard import SafetyGuard
from ..utils.diff_tracker import DiffTracker
from ..validation.validation_engine import ValidationEngine as Validator
from ..safety.runtime_sandbox import RuntimeSandbox
from ..v2.test_runner import TestRunner
from ..v2.semantic_scorer import SemanticScorer as SemanticAnalyzer
from ..validation.adaptive_validator import AdaptiveValidator
from ..v2.version_manager import VersionManager



def build_fixer_v3(legacy_fixer=None, enabled=False):
    """
    Central builder for FixerV3

    This is the ONLY place where:
    - all components are wired
    - dependencies are injected
    """

    # 🔹 orchestration core
    decision_engine = DecisionEngine()
    flow_controller = FixFlowController()
    observability = Observability()

    pipeline = PipelineOrchestrator(
        decision_engine=decision_engine,
        flow_controller=flow_controller,
        observability=observability
    )

    # 🔹 components bundle (passed into FixerV3)
    components = {
        "planner": MultiStepPlanner(),
        "observability": observability,
        "decision_engine": decision_engine,
        "flow_controller": flow_controller,

        # REQUIRED CORE (missing)
        "patch_engine": PatchEngine(),
        "safety_guard": SafetyGuard(),
        "diff_tracker": DiffTracker(),
        "validator": Validator(),
        "sandbox": RuntimeSandbox(),
        "tester": TestRunner(),
        "semantic": SemanticAnalyzer(),
        "adaptive_validator": AdaptiveValidator(),
        "version_manager": VersionManager(),

        # existing
        "strategy_tree": StrategyTree(),
        "exploration_controller": ExplorationController(),
        "root_cause_extractor": RootCauseExtractor(),
        "confidence_engine": ConfidenceEngine(),
        "retry_intelligence": RetryIntelligence(),
        "failure_memory": FailureMemory(),
        "reinforcement_engine": ReinforcementEngine(),

        # extra (unused currently)
        "safe_refactor_engine": SafeRefactorEngine(),
        "batch_executor": BatchExecutor(),
        "dependency_graph": DependencyGraph(),
        # execution
        "parallel_simulator": ParallelSimulator(),
        "rollback_graph": RollbackGraph(),
        "impact_analyzer": ImpactAnalyzer(),

        # graph
        "symbol_table": SymbolTable(),
        "consistency_validator": ConsistencyValidator(),
        "contract_validator": ContractValidator(),
        "refactor_planner": RefactorPlanner(),

        # validation
        "semantic_diff_engine": SemanticDiffEngine(),
        "regression_detector": RegressionDetector(),
        "differential_tester": DifferentialTester(),
        "runtime_analyzer": RuntimeAnalyzer(),
        "smart_test_generator": SmartTestGenerator(),

        # intelligence
        "error_clusterer": ErrorClusterer(),
        "fix_deduplicator": FixDeduplicator(),
        "strategy_learning_engine": StrategyLearningEngine(),

        # learning
        "context_retriever": ContextRetriever(),
        "pattern_generalizer": PatternGeneralizer(),

        # planning
        "goal_generator": GoalGenerator(),
        "self_improvement_loop": SelfImprovementLoop(),
    }

    fixer = FixerV3(
        pipeline_orchestrator=pipeline,
        legacy_fixer=legacy_fixer,
        enabled=enabled,
        components=components
    )
    
    # minimal interface validation (prevent silent runtime crashes)
    required_methods = {
        "validator": ["validate"],
        "tester": ["run"],
        "sandbox": ["run_code"],
        "patch_engine": ["apply"],
        "safety_guard": ["is_safe"],
    }

    for name, methods in required_methods.items():
        obj = components.get(name)

        if obj is None:
            raise RuntimeError(f"[FixerV3] Missing component: {name}")

        for m in methods:
            if not hasattr(obj, m):
                raise RuntimeError(f"[FixerV3] Invalid component '{name}' missing method '{m}'")

    return fixer, components