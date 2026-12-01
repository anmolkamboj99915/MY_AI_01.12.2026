import os
import sys

# ✅ FIX: ensure project root is in sys.path
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, ".."))

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


from core_modules.v1.indexer.indexer import build_index
from core_modules.v1.analyzer.analyzer import analyze_project
from core_modules.v1.graph.graph import build_graph
from core_modules.v1.resolver.resolver import (
    load_memory,
    save_memory,
    resolve_file_imports
)
from core_modules.v1.injector.injector import create_injector
from core_modules.v1.rewriter.rewriter import rewrite_project

# ✅ NEW: FLOW
from core_modules.v1.flow import build_call_graph, resolve_identity


# === CONFIG ===
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

PROJECT_BASE = os.path.dirname(os.path.dirname(SCRIPT_DIR))

DEFAULT_PATH = os.path.join(SCRIPT_DIR, "log_backup_path", "project_paths.txt")
ALT_PATH = os.path.join(SCRIPT_DIR, "path_file", "file_path.txt")

if os.path.exists(DEFAULT_PATH):
    PATH_FILE = DEFAULT_PATH
elif os.path.exists(ALT_PATH):
    PATH_FILE = ALT_PATH
else:
    raise FileNotFoundError(
        f"No valid path file found. Checked:\n{DEFAULT_PATH}\n{ALT_PATH}"
    )

MEMORY_FILE = os.path.join(
    SCRIPT_DIR,
    "import_memory.json"
)


# ==========================================================
# MAIN PIPELINE
# ==========================================================
def run_import_system(dry_run=True):

    print("\n🚀 Intelligent Import System Started\n")

    # ======================================================
    # 1️⃣ INDEX
    # ======================================================
    index_data = build_index(PROJECT_BASE, PATH_FILE)

    if not isinstance(index_data, dict):
        raise TypeError("build_index must return a dict")

    all_modules = index_data.get("all_modules") or []
    module_to_path = index_data.get("module_to_path") or {}

    if not isinstance(all_modules, (list, set, tuple)):
        all_modules = []

    if not isinstance(module_to_path, dict):
        module_to_path = {}

    print(f"📦 Modules Loaded: {len(all_modules)}")

    if not module_to_path:
        print("⚠️ No modules found. Exiting.")
        return

    # ======================================================
    # 2️⃣ ANALYZE
    # ======================================================
    analysis = analyze_project(module_to_path)

    if not isinstance(analysis, dict):
        raise TypeError("analyze_project must return a dict")

    print(f"🧠 Files Analyzed: {len(analysis)}")

    # ======================================================
    # 3️⃣ GRAPH
    # ======================================================
    graph_data = build_graph(analysis)

    if not isinstance(graph_data, dict):
        raise TypeError("build_graph must return a dict")

    graph = graph_data.get("graph") or {}

    if not isinstance(graph, dict):
        graph = {}

    print(f"🕸️ Graph Nodes: {len(graph)}")

    # ======================================================
    # 3.5️⃣ FLOW
    # ======================================================
    flow_data = build_call_graph(module_to_path)

    if not isinstance(flow_data, dict):
        flow_data = {}

    call_graph = flow_data.get("call_graph", {})
    definitions = flow_data.get("definitions", {})

    identity_map = resolve_identity(definitions)

    if not isinstance(call_graph, dict):
        call_graph = {}

    if not isinstance(identity_map, dict):
        identity_map = {}

    print(f"🔁 Flow Nodes: {len(call_graph)} | Identities: {len(identity_map)}")

    # ======================================================
    # ✅ FIX: ensure graph merge safe (no mutation side effects)
    # ======================================================
    if isinstance(call_graph, dict):
        for k, v in call_graph.items():
            if not isinstance(k, str) or not k:
                continue
            if not isinstance(v, (list, set, tuple)):
                continue

            existing = graph.get(k)
            if not isinstance(existing, set):
                existing = set(existing) if isinstance(existing, (list, tuple)) else set()

            for item in v:
                if isinstance(item, str) and item:
                    existing.add(item)

            graph[k] = existing

    # ======================================================
    # 4️⃣ MEMORY
    # ======================================================
    memory = load_memory(MEMORY_FILE)

    if memory is None:
        memory = {}

    if not isinstance(memory, dict):
        raise TypeError("load_memory must return a dict or None")

    # ======================================================
    # 5️⃣ INJECTOR
    # ======================================================
    injector = create_injector(index_data)

    if injector is None:
        raise ValueError("create_injector returned None")

    # ======================================================
    # 6️⃣ RESOLVE
    # ======================================================
    resolution_map = {}

    for module in sorted(analysis.keys()):
        file_analysis = analysis.get(module)

        if not isinstance(module, str) or not isinstance(file_analysis, dict):
            continue

        try:
            resolutions = resolve_file_imports(
                module,
                file_analysis,
                index_data,
                graph,
                memory,
                injector
            )
        except Exception:
            continue

        if isinstance(resolutions, (list, tuple)) and resolutions:
            resolution_map[module] = resolutions

    print(f"🔍 Files with import data: {len(resolution_map)}")

    # ======================================================
    # 7️⃣ REWRITE
    # ======================================================
    changed_files = rewrite_project(
        resolution_map,
        index_data,
        dry_run=dry_run
    )

    if not isinstance(changed_files, list):
        changed_files = []

    # ======================================================
    # 8️⃣ SAVE MEMORY
    # ======================================================
    save_memory(MEMORY_FILE, memory)

    # ======================================================
    # FINAL OUTPUT
    # ======================================================
    print("\n==============================")
    print(f"Mode: {'DRY RUN' if dry_run else 'LIVE'}")
    print(f"Files Updated: {len(changed_files)}")
    print("==============================\n")


# ==========================================================
# ENTRY POINT
# ==========================================================
if __name__ == "__main__":
    run_import_system(dry_run=True)