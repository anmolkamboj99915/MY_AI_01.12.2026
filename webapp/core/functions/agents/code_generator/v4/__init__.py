__all__ = [
    "FeedbackIntegrator",
    "ProjectExpander",
    "LearningOrchestrator",
    "MultiAgentLoop"
]

# EAGER SAFE EXPORTS FOR TOOLING (no heavy cost)
try:
    from .feedback_integrator import FeedbackIntegrator
    from .project_expander import ProjectExpander
    from .learning_orchestrator import LearningOrchestrator
    from .multi_agent_loop import MultiAgentLoop
except Exception:
    # fallback to lazy loading via __getattr__
    pass


def __getattr__(name):
    if name == "FeedbackIntegrator":
        from .feedback_integrator import FeedbackIntegrator
        return FeedbackIntegrator
    if name == "ProjectExpander":
        from .project_expander import ProjectExpander
        return ProjectExpander
    if name == "LearningOrchestrator":
        from .learning_orchestrator import LearningOrchestrator
        return LearningOrchestrator
    if name == "MultiAgentLoop":
        from .multi_agent_loop import MultiAgentLoop
        return MultiAgentLoop
    raise AttributeError(f"module {__name__} has no attribute {name}")

