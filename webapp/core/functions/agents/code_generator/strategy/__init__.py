__all__ = [
    "StrategyExecutor",
    "MilestoneTracker"
]


def __getattr__(name):
    if name == "StrategyExecutor":
        from .strategy_executor import StrategyExecutor
        return StrategyExecutor

    if name == "MilestoneTracker":
        from .milestone_tracker import MilestoneTracker
        return MilestoneTracker

    raise AttributeError(f"module {__name__} has no attribute {name}")