__all__ = [
    "PlannerContextAdapter",
    "TrendInjector",
    "RepoPatternAdapter",
    "CrossProjectIntelligence",
    "AgentRegistry",
    "DistributedMemoryBus",
    "IntelligenceFusion",
    "FeatureSolutionMapper",
    "GitHubLiveLearning",
    "build_intelligence",
]


def __getattr__(name):
    if name == "PlannerContextAdapter":
        from .planner_context_adapter import PlannerContextAdapter
        globals()[name] = PlannerContextAdapter
        return PlannerContextAdapter

    if name == "TrendInjector":
        from .trend_injector import TrendInjector
        globals()[name] = TrendInjector
        return TrendInjector

    if name == "RepoPatternAdapter":
        from .repo_pattern_adapter import RepoPatternAdapter
        globals()[name] = RepoPatternAdapter
        return RepoPatternAdapter

    if name == "CrossProjectIntelligence":
        from .cross_project_intelligence import CrossProjectIntelligence
        globals()[name] = CrossProjectIntelligence
        return CrossProjectIntelligence

    if name == "AgentRegistry":
        from .agent_registry import AgentRegistry
        globals()[name] = AgentRegistry
        return AgentRegistry

    if name == "DistributedMemoryBus":
        from .distributed_memory_bus import DistributedMemoryBus
        globals()[name] = DistributedMemoryBus
        return DistributedMemoryBus

    if name == "IntelligenceFusion":
        from .intelligence_fusion import IntelligenceFusion
        globals()[name] = IntelligenceFusion
        return IntelligenceFusion

    if name == "FeatureSolutionMapper":
        from .feature_solution_mapper import FeatureSolutionMapper
        globals()[name] = FeatureSolutionMapper
        return FeatureSolutionMapper

    if name == "GitHubLiveLearning":
        from .github_live_learning import GitHubLiveLearning
        globals()[name] = GitHubLiveLearning
        return GitHubLiveLearning

    raise AttributeError(f"module {__name__} has no attribute {name}")


def build_intelligence():
    try:
        from .intelligence_fusion import IntelligenceFusion
        return IntelligenceFusion()
    except Exception as e:
        try:
            from core.functions.logging.logger import log_error
            log_error(f"[INTELLIGENCE] Build failed → {e}")
        except Exception:
            pass
        return None