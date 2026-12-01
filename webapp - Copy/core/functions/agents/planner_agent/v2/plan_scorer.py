import re 

def score_plan(parsed):
    score = 0

    if not isinstance(parsed, dict):
        return 0

    # project_name validation (preserve old behavior)
    project_name = parsed.get("project_name")
    if isinstance(project_name, str) and project_name.strip():
        score = min(score + 20, 100)

    folders = parsed.get("folders", [])
    files = parsed.get("files", [])

    if not isinstance(folders, list):
        folders = []

    if not isinstance(files, list):
        files = []

    # normalize + deduplicate folders
    clean_folders = []
    seen_folders = set()

    for f in folders:
        if isinstance(f, str):
            f = re.sub(r"/+", "/", f.strip().replace("\\", "/"))

            if f.startswith("./"):
                f = f[2:]

            if f.endswith("/") and len(f) > 1:
                f = f[:-1]

            if f in {"", "/", ".", "./"}:
                continue

            key = f.lower()
            if key not in seen_folders:
                seen_folders.add(key)
                clean_folders.append(f)

    if len(clean_folders) > 2:
        score = min(score + 20, 100)

    # normalize + deduplicate paths
    paths = []
    seen_paths = set()

    for f in files:
        if isinstance(f, dict):
            path = f.get("path")
        else:
            path = f

        if isinstance(path, str):
            path = re.sub(r"/+", "/", path.strip().replace("\\", "/"))

            if path.startswith("./"):
                path = path[2:]

            if path.endswith("/") and len(path) > 1:
                path = path[:-1]

            if path in {"", "/", ".", "./"}:
                continue

            key = path.lower()

            if key not in seen_paths:
                seen_paths.add(key)
                paths.append(path)

    if len(paths) > 3:
        score = min(score + 30, 100)

    # checks (preserve old + extend safely)
    has_test = any(("test" in p or "tests" in p) for p in paths)
    has_config = any(("config" in p or "settings" in p) for p in paths)
    has_env = any(".env" in p for p in paths)

    if has_test:
        score = min(score + 10, 100)
        

    if has_config or has_env:
        score = min(score + 10, 100)

    # cap score safely
    return min(score, 100)

def score_plan_advanced(parsed):
    """
    Advanced scoring layer (non-breaking).
    Uses graph + execution + structure signals.
    """

    if not isinstance(parsed, dict):
        return 0

    score = score_plan(parsed)  # preserve old scoring

    # ---------------- GRAPH SIGNALS ----------------
    graph = parsed.get("task_graph")
    execution = parsed.get("execution_plan")
    simulation = parsed.get("simulation")

    # ---- GRAPH QUALITY ----
    if isinstance(graph, dict):
        nodes = graph.get("nodes", {})

        # ✅ normalize dict → list
        if isinstance(nodes, dict):
            node_list = list(nodes.values())
        elif isinstance(nodes, list):
            node_list = nodes
        else:
            node_list = []

        if len(node_list) > 3:
            score = min(score + 10, 100)

        # dependency richness
        dep_count = 0

        for n in node_list:
            if not isinstance(n, dict):
                continue

            deps = n.get("depends_on", [])

            if isinstance(deps, list):
                dep_count += len(deps)
            elif deps:
                dep_count += 1  # fallback for single dependency

        if dep_count > 2:
            score = min(score + 10, 100)

    # ---- EXECUTION PLAN QUALITY ----
    if isinstance(execution, dict):
        steps = execution.get("steps", [])
        if isinstance(steps, list):

            # multi-step execution
            if len(steps) > 1:
                score = min(score + 10, 100)

            # parallelism
            parallel_steps = sum(1 for s in steps if isinstance(s, list) and len(s) > 1)
            if parallel_steps > 0:
                score = min(score + 10, 100)

    # ---- SIMULATION METRICS ----
    if isinstance(simulation, dict):
        metrics = simulation.get("metrics", {})

        if isinstance(metrics, dict):
            try:
                total_tasks = int(metrics.get("total_tasks", 0))
            except Exception:
                total_tasks = 0

            if total_tasks > 3:
                score = min(score + 5, 100)

            try:
                parallel_steps_metric = int(metrics.get("parallel_steps", 0))
            except Exception:
                parallel_steps_metric = 0

            if parallel_steps_metric > 0:
                score = min(score + 5, 100)

    # ---- PENALTIES ----
    if isinstance(simulation, dict) and not simulation.get("valid", True):
        score = max(score - 20, 0)

    return max(0, min(score, 100))