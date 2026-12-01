from ..resolver_core import resolve_import


def resolve_file_imports(module, file_analysis, index_data, graph, memory, injector):
    results = []
    seen = set()

    if not isinstance(module, str) or not module.strip():
        return results

    if not isinstance(file_analysis, dict):
        return results

    if not isinstance(index_data, dict):
        return results

    imports = file_analysis.get("imports")
    if not isinstance(imports, list):
        return results

    if not isinstance(graph, dict):
        graph = {}

    if not isinstance(memory, dict):
        memory = {}

    def safe_lineno(x):
        if isinstance(x, dict):
            val = x.get("lineno", 0)
            return val if isinstance(val, int) else 0
        return 0

    for imp in sorted(imports, key=safe_lineno):
        if not isinstance(imp, dict):
            continue

        original = imp.get("module")

        if not isinstance(original, str) or not original.strip():
            continue
        original = original.strip()

        names = imp.get("names")
        if not isinstance(names, (list, tuple)):
            names = []
        else:
            names = [n.strip() for n in names if isinstance(n, str) and n.strip()]

        imp_type = imp.get("type") if isinstance(imp.get("type"), str) else None

        key = (
            imp_type,
            original,
            tuple(names)
        )

        if key in seen:
            continue
        seen.add(key)

        try:
            resolved = resolve_import(
                original,
                module,
                index_data,
                graph,
                memory,
                injector
            )
        except Exception:
            continue

        if isinstance(resolved, str):
            resolved = resolved.strip()
        else:
            continue

        if not resolved or resolved == original:
            continue

        lineno = imp.get("lineno")
        if not isinstance(lineno, int):
            lineno = 0

        results.append({
            "original": original,
            "resolved": resolved,
            "lineno": lineno,
            "type": imp_type
        })

    return results