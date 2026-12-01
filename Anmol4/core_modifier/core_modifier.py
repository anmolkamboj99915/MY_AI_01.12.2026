import os
import ast
import time

# === AUTO ROOT DETECTION ===
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(os.path.dirname(SCRIPT_DIR))

PATH_FILE = os.path.join(SCRIPT_DIR, "project_path.txt")

EXCLUDED_DIRS = {
    ".venv", "__pycache__", ".git", "migrations",
    "log_backup", "log_backup_path", "logs", "log",
    "css", "html", "javascript", "python", "django"
}

LOG_FILE = os.path.join(PROJECT_ROOT, "import_fix_log.txt")

SAFE_IMPORT_PREFIXES = (
    "os", "sys", "json", "re", "time", "math",
    "random", "datetime", "typing", "subprocess",
    "pathlib", "collections"
)

# 🔥 TARGET ROOT TO INJECT
INJECT_ROOT = "core"
INJECT_LAYER = "functions"


# === BUILD FILE MAP ===
def build_file_map():
    """Build a basename-to-module map from the configured Python file list.

    Raises:
        FileNotFoundError: If the project path list is missing.
    """
    file_map = {}

    if not os.path.exists(PATH_FILE):
        raise FileNotFoundError(f"project_path.txt not found at: {PATH_FILE}")

    with open(PATH_FILE, "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f if line.strip()]

    for full_path in lines:
        if not full_path.endswith(".py"):
            continue

        rel_path = os.path.relpath(full_path, PROJECT_ROOT)
        module_path = rel_path.replace("\\", ".").replace("/", ".").replace(".py", "")

        file_name = os.path.basename(full_path).replace(".py", "")
        file_map.setdefault(file_name, []).append(module_path)

    return file_map


# === PICK BEST MATCH ===
def pick_best_match(candidates):
    """Return the first module candidate in path-list order."""
    return candidates[0]


# === AST ANALYSIS ===
def analyze_imports(source):
    """Extract direct imports as (kind, module, line number) tuples."""
    try:
        tree = ast.parse(source)
        imports = []

        for node in ast.iter_child_nodes(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append(("import", alias.name, node.lineno))

            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    imports.append(("from", node.module, node.lineno))

        return imports

    except Exception:
        return []


# === 🔥 INJECT FUNCTIONS LAYER ===
def inject_functions_layer(module):
    """Insert the configured functions layer into a core module path."""
    parts = module.split(".")

    if parts[0] != INJECT_ROOT:
        return module

    # already has functions
    if len(parts) > 1 and parts[1] == INJECT_LAYER:
        return module

    # inject after root
    return ".".join([parts[0], INJECT_LAYER] + parts[1:])


# === RESOLVE IMPORT ===
def resolve_import(module, file_map, all_modules):
    """Resolve an import to a known project module, if possible."""
    if not module:
        return None

    if module.startswith("."):
        return None

    if module.split(".")[0] in SAFE_IMPORT_PREFIXES:
        return None

    # inject layer first
    injected_module = inject_functions_layer(module)

    # Prefer full module matches before filename fallbacks to avoid ambiguous basenames.
    if injected_module in all_modules:
        return injected_module

    # exact match original
    if module in all_modules:
        return module

    # fallback by filename
    base = module.split(".")[-1]

    if base in file_map:
        candidates = file_map[base]

        if len(candidates) > 1:
            print(f"[MULTIPLE MATCHES] {module} → {candidates}")

        best = pick_best_match(candidates)

        # try inject on best
        injected_best = inject_functions_layer(best)

        if injected_best in all_modules:
            return injected_best

        return best

    return None


# === SAFE LINE REWRITE ===
def rewrite_line(line, new_module, import_type):
    """Replace the module portion of a supported import statement."""
    stripped = line.strip()

    if import_type == "import" and stripped.startswith("import "):
        original = stripped.replace("import ", "").split(",")[0].strip().split(" as ")[0]
        return line.replace(original, new_module)

    if import_type == "from" and stripped.startswith("from "):
        parts = stripped.split(" import ", 1)
        if len(parts) == 2:
            original = parts[0].replace("from ", "").strip()
            return line.replace(original, new_module)

    return line


# === PROCESS FILE ===
def process_file(file_path, file_map, all_modules, dry_run=True):
    """Rewrite resolvable imports and return the path if the file would change."""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            lines = f.readlines()

        source = "".join(lines)
        imports = analyze_imports(source)

        if not imports:
            return None

        updated = False

        for import_type, module, lineno in imports:
            new_module = resolve_import(module, file_map, all_modules)

            if not new_module or new_module == module:
                continue

            idx = lineno - 1
            old_line = lines[idx]

            new_line = rewrite_line(old_line, new_module, import_type)

            if new_line != old_line:
                lines[idx] = new_line
                updated = True

        if updated:
            print(f"[UPDATED] {file_path}")

            if not dry_run:
                with open(file_path, "w", encoding="utf-8") as f:
                    f.writelines(lines)

            return file_path

    except Exception as e:
        print(f"[ERROR] {file_path}: {e}")

    return None


# === WALK PROJECT ===
def run_import_fixer(dry_run=True):
    """Scan the project and resolve imports; default to reporting changes only."""
    file_map = build_file_map()
    all_modules = set(m for v in file_map.values() for m in v)

    changed_files = []

    print("\n🚀 HYBRID Import Fixer + Functions Injector Started")
    print(f"PROJECT_ROOT: {PROJECT_ROOT}")
    print(f"PATH_FILE: {PATH_FILE}")
    print(f"Loaded modules: {len(all_modules)}")
    print(f"Mode: {'DRY RUN' if dry_run else 'LIVE'}\n")

    for dirpath, dirnames, filenames in os.walk(PROJECT_ROOT):

        dirnames[:] = [d for d in dirnames if d not in EXCLUDED_DIRS]

        for filename in filenames:
            if filename.endswith(".py"):
                file_path = os.path.join(dirpath, filename)

                result = process_file(file_path, file_map, all_modules, dry_run)

                if result:
                    changed_files.append(result)

    if changed_files:
        with open(LOG_FILE, "a", encoding="utf-8") as log:
            log.write(f"\n=== RUN @ {time.ctime()} ===\n")
            for f in changed_files:
                log.write(f"{f}\n")

    print(f"\n✅ Done. Files updated: {len(changed_files)}")


# === ENTRY ===
if __name__ == "__main__":
    run_import_fixer(dry_run=True)
    # run_import_fixer(dry_run=False)