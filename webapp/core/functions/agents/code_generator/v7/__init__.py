__all__ = [
    "CodeGenerator",
    "ArchitectureEvolver",
    "ArchitectureMutationEngine",
    "EvolutionCouncil",
]


def __getattr__(name):
    if name == "CodeGenerator":
        from .code_generator import CodeGenerator
        globals()[name] = CodeGenerator
        return CodeGenerator

    if name == "ArchitectureEvolver":
        from .architecture_evolver import ArchitectureEvolver
        globals()[name] = ArchitectureEvolver
        return ArchitectureEvolver

    if name == "ArchitectureMutationEngine":
        from .architecture_mutation_engine import ArchitectureMutationEngine
        globals()[name] = ArchitectureMutationEngine
        return ArchitectureMutationEngine

    if name == "EvolutionCouncil":
        from .evolution_council import EvolutionCouncil
        globals()[name] = EvolutionCouncil
        return EvolutionCouncil

    raise AttributeError(f"module {__name__} has no attribute {name}")
