__all__ = ["EvolutionController", "SelfEvolver"]

# Preload for import * safety
from .evolution_controller import EvolutionController
from .self_evolver import SelfEvolver


def __getattr__(name):
    if name == "EvolutionController":
        from .evolution_controller import EvolutionController
        return EvolutionController

    if name == "SelfEvolver":
        from .self_evolver import SelfEvolver
        return SelfEvolver

    raise AttributeError(f"module {__name__} has no attribute {name}")