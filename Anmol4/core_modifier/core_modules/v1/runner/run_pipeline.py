import os
import sys

# ✅ FIX: ensure project root is in sys.path (for direct execution)
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, "..", "..", ".."))

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


from core_modules.v1.indexer.v2.build_index import build_index
from core_modules.v1.analyzer.v2.analyze_project.v3.analyze_project import analyze_project
from core_modules.v1.graph.v2.build_graph import build_graph
from core_modules.v1.resolver.v2.resolver_core.v3.resolve_import import resolve_import
from core_modules.v1.resolver.v2.memory.memory import load_memory, save_memory
from core_modules.v1.rewriter.v2.project_rewriter import rewrite_project
from core_modules.v1.injector.v2.factory import create_injector


def run_pipeline(project_root, path_file, memory_file, dry_run=True):

    if not isinstance(project_root, str) or not os.path.isdir(project_root):
        raise ValueError("Invalid project_root")

    if not isinstance(path_file, str) or not os.path.exists(path_file):
        raise ValueError("Invalid path_file")

    if not isinstance(memory_file, str):
        raise ValueError("Invalid memory_file")

    # =========================
    # 1. INDEXER
    # =========================
    index_data = build_index(project_root, path_file)
    if not isinstance(index_data, dict):
        raise TypeError("build_index must return dict")

    module_to_path = index_data.get("module_to_path")
    if not isinstance(module_to_path, dict):
        raise TypeError("index_data['module_to_path'] must be a dict")

    if not module_to_path:
        return {
            "changed_files": [],
            "resolutions": {}
        }

    # =========================
    # 2. ANALYZER
    # =========================
    analysis = analyze_project(module_to_path)
    if not isinstance(analysis, dict):
        raise TypeError("analyze_project must return dict")

    # =========================
    # 3. GRAPH
    # =========================
    graph_data = build_graph(analysis)
    if not isinstance(graph_data, dict):
        raise TypeError("build_graph must return dict")

    graph = graph_data.get("graph", {})
    reverse_graph = graph_data.get("reverse_graph", {})

    if not isinstance(graph, dict):
        raise TypeError("graph_data['graph'] must be a dict")

    if not isinstance(reverse_graph, dict):
        raise TypeError("graph_data['reverse_graph'] must be a dict")

    # =========================
    # 4. MEMORY
    # =========================
    memory = load_memory(memory_file)

    if memory is None:
        memory = {}

    if not isinstance(memory, dict):
        raise TypeError("load_memory must return a dict")

    # =========================
    # 5. INJECTOR
    # =========================
    injector = create_injector(index_data)

    if injector is None:
        raise ValueError("create_injector returned None")

    # =========================
    # 6. RESOLVER
    # =========================
    resolution_map = {}

    for module, data in analysis.items():
        if not isinstance(module, str) or not isinstance(data, dict):
            continue

        imports = data.get("imports") or []
        if not isinstance(imports, list):
            continue

        for imp in imports:
            if not isinstance(imp, dict):
                continue

            name = imp.get("module")
            if not isinstance(name, str) or not name.strip():
                continue

            name = name.strip()

            try:
                resolved = resolve_import(
                    name,
                    module,
                    index_data,
                    reverse_graph,
                    memory,
                    injector
                )
            except Exception:
                continue

            if not isinstance(resolved, str) or not resolved.strip():
                continue

            resolved = resolved.strip()

            if resolved == name:
                continue

            lineno = imp.get("lineno")
            if not isinstance(lineno, int) or lineno <= 0:
                continue

            resolution_map.setdefault(module, []).append({
                "original": name,
                "resolved": resolved,
                "lineno": lineno,
                "type": imp.get("type") if isinstance(imp.get("type"), str) else None
            })

    # =========================
    # 7. REWRITER
    # =========================
    changed_files = rewrite_project(
        resolution_map,
        index_data,
        dry_run=dry_run
    )

    if not isinstance(changed_files, list):
        raise TypeError("rewrite_project must return a list")

    # =========================
    # 8. SAVE MEMORY
    # =========================
    save_memory(memory_file, memory)

    return {
        "changed_files": changed_files,
        "resolutions": resolution_map
    }


if __name__ == "__main__":
    print("⚠️ This script is meant to be imported, not run directly.")