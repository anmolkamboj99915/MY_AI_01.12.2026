__all__ = [
    "CodeGenerator",
    "DebuggerAgent",
    "FixerAgent",
    "ReviewerAgent",
    "PlannerAgent",
    "KnowledgeAgent",
]


def __getattr__(name):
    if name == "CodeGenerator":
        from .code_generator import CodeGenerator

        globals()[name] = CodeGenerator
        return CodeGenerator

    if name == "DebuggerAgent":
        from .debugger_agent import DebuggerAgent

        globals()[name] = DebuggerAgent
        return DebuggerAgent

    if name == "FixerAgent":
        from .fixer_agent import FixerAgent

        globals()[name] = FixerAgent
        return FixerAgent

    if name == "ReviewerAgent":
        from .reviewer_agent import ReviewerAgent

        globals()[name] = ReviewerAgent
        return ReviewerAgent

    if name == "PlannerAgent":
        from .planner_agent import PlannerAgent

        globals()[name] = PlannerAgent
        return PlannerAgent

    if name == "KnowledgeAgent":
        from .knowledge_agent import KnowledgeAgent

        globals()[name] = KnowledgeAgent
        return KnowledgeAgent

    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
