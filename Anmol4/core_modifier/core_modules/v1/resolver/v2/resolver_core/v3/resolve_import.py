from .guards import should_skip_module
from .resolve_direct import resolve_direct
from .resolve_injected import resolve_injected
from .resolve_parent import resolve_parent
from .find_candidates import find_candidates
from .resolve_single import resolve_single
from .resolve_feature import resolve_feature
from .resolve_graph import resolve_graph
from .resolve_sibling import resolve_sibling
from .resolve_fallback import resolve_fallback
from .resolve_ambiguous import resolve_ambiguous


def resolve_import(module, current_module, index_data, graph, memory, injector):
    if not isinstance(index_data, dict):
        raise TypeError("index_data must be a dict")

    if not isinstance(module, str) or not isinstance(current_module, str):
        raise TypeError("module and current_module must be strings")

    module = module.strip().lower()
    current_module = current_module.strip().lower()

    if not module:
        raise ValueError("module cannot be empty or whitespace")

    all_modules = index_data.get("all_modules")
    if not isinstance(all_modules, (list, set, tuple)):
        raise ValueError("index_data['all_modules'] must be a list, set, or tuple")

    if memory is None:
        memory = {}

    if not isinstance(memory, dict):
        raise TypeError("memory must be a dict or None")

    if not isinstance(graph, dict):
        graph = {}

    if should_skip_module(module, current_module, memory):
        return None

    result = resolve_direct(module, all_modules, memory)
    if result:
        return result

    if injector is not None and not hasattr(injector, "inject"):
        raise TypeError("injector must have an 'inject' method or be None")

    if injector is not None:
        result = resolve_injected(module, injector, all_modules, memory)
        if result:
            return result

    result = resolve_parent(module, current_module, index_data, all_modules, memory)
    if result:
        return result

    candidates = find_candidates(module, all_modules)

    if not isinstance(candidates, (list, set, tuple)):
        candidates = []

    candidates = [
        c.strip().lower()
        for c in candidates
        if isinstance(c, str) and c.strip()
    ]

    result = resolve_single(module, candidates, memory)
    if result is not None:
        return result

    result = resolve_feature(module, current_module, candidates, index_data, memory)
    if result:
        return result

    result = resolve_graph(module, current_module, candidates, graph, memory)
    if result:
        return result

    result = resolve_sibling(module, current_module, candidates, index_data, memory)
    if result:
        return result

    result = resolve_fallback(module, candidates, index_data, memory)
    if result is not None:
        return result

    module_to_feature = index_data.get("module_to_feature", {})
    if not isinstance(module_to_feature, dict):
        module_to_feature = {}

    context = {
        "reverse_graph": graph,
        "module_to_feature": module_to_feature
    }

    return resolve_ambiguous(module, candidates, context)