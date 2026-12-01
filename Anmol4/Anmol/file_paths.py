import os
import time
import glob
import json
import hashlib
import argparse
from typing import Dict, Set, List

# === Settings ===
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
LOG_DIR = os.path.join(PROJECT_ROOT, "log_backup_path")
os.makedirs(LOG_DIR, exist_ok=True)

STRUCTURE_FILE = os.path.join(LOG_DIR, "project_paths.txt")
HASH_FILE = os.path.join(LOG_DIR, "project_hashes.json")
MEMORY_FILE = os.path.join(LOG_DIR, "structure_memory.json")

timestamp = time.strftime("%Y%m%d_%H%M%S")
TIMESTAMPED_FILE = os.path.join(LOG_DIR, f"project_paths_{timestamp}.txt")

# === Exclusions ===
EXCLUDED_DIRS: Set[str] = {
    ".git", ".vscode", "__pycache__", ".pytest_cache", "logs",
    "node_modules", ".venv", ".anm", ".idea", "migrations",
    "build", "dist", ".next", ".cache", ".parcel-cache",
    "projects", "EXTRAA", "log_backup", "database", "javascript",
    "html", "django", "css", "python", "Anmol3", "log_backup_path",
    "Anmol", "Anmol2", "Anmol4", "test_cases",
    "code_generator",
    "debugger_agent",
    # "fixer_agent",
    # "knowledge_agent",
    # "planner_agent",
    # "reviewer_agent",
    # "collaboration",
    # "intelligence",
    # "memory",
    # "runtime",
    # "strategy",
    # "v1",
    # "v2",
    # "v3",
    # "v4",
    # "v5",
    # "v6",
    # "v7",
}

IGNORED_SUFFIXES: Set[str] = {
    ".db", ".wav", ".png", ".jpg", ".jpeg", ".gif"
}

FORCE_INCLUDE_FILES: Set[str] = {"main.py", "config.py"}
FORCE_INCLUDE_DIRS: Set[str] = {"modules"}

# === Tracking ===
file_hashes: Dict[str, str] = {}

# === Utils ===
def should_exclude(path: str) -> bool:
    parts = os.path.normpath(path).split(os.sep)
    return any(part in EXCLUDED_DIRS for part in parts)
# def should_exclude(path: str) -> bool:
#     parts = os.path.normpath(path).split(os.sep)

#     if os.path.splitext(path)[1].lower() == ".py":
#         return False

#     return any(part in EXCLUDED_DIRS for part in parts)

def is_force_included(path: str) -> bool:
    rel = os.path.relpath(path, PROJECT_ROOT)
    filename = os.path.basename(path)
    parts = rel.split(os.sep)
    return filename in FORCE_INCLUDE_FILES or any(p in FORCE_INCLUDE_DIRS for p in parts)

def hash_file(path: str) -> str:
    try:
        with open(path, "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()
    except Exception:
        return "ERROR"

# === Core Logic ===
def collect_paths(file_list: List[str]) -> str:
    global file_hashes
    file_hashes.clear()

    output_lines = []

    for path in sorted(set(file_list)):
        if not os.path.exists(path):
            continue

        # Skip excluded dirs/files unless forced
        if should_exclude(path) and not is_force_included(path):
            continue

        if os.path.isfile(path):
            suffix = os.path.splitext(path)[1].lower()

            if suffix in IGNORED_SUFFIXES and not is_force_included(path):
                continue

            file_hashes[path] = hash_file(path)

        # ✅ SAVE FULL ABSOLUTE PATH
        output_lines.append(os.path.abspath(path))

    return "\n".join(output_lines)

# === Memory Compare ===
def compare_with_last_memory() -> Dict[str, List[str]]:
    if not os.path.exists(MEMORY_FILE):
        return {"Added": [], "Removed": [], "Changed": []}

    with open(MEMORY_FILE, "r", encoding="utf-8") as f:
        last = json.load(f).get("hashes", {})

    added = [f for f in file_hashes if f not in last]
    removed = [f for f in last if f not in file_hashes]
    changed = [f for f in file_hashes if f in last and file_hashes[f] != last[f]]

    return {"Added": added, "Removed": removed, "Changed": changed}

# === Save ===
def save_json_hashes():
    with open(HASH_FILE, "w", encoding="utf-8") as f:
        json.dump(file_hashes, f, indent=2)

def cleanup_old_snapshots(max_files: int = 5):
    all_files = sorted(
        glob.glob(os.path.join(LOG_DIR, "project_paths_*.txt")),
        reverse=True
    )
    for old in all_files[max_files:]:
        try:
            os.remove(old)
        except Exception as e:
            print(f"⚠️ Couldn't delete {old}: {e}")

# === Main ===
def write_paths(args):
    print(f"📦 Scanning: {PROJECT_ROOT}")

    collected = []

    for dirpath, dirnames, filenames in os.walk(PROJECT_ROOT):
    # 🔥 CRITICAL FIX: stop os.walk from entering excluded dirs
        dirnames[:] = [
            d for d in dirnames
            if not should_exclude(os.path.join(dirpath, d))
        ]

        if should_exclude(dirpath) and not any(p in FORCE_INCLUDE_DIRS for p in parts):
            continue

        # ✅ include directory itself
        collected.append(dirpath)

        for filename in filenames:
            collected.append(os.path.join(dirpath, filename))

    collected = sorted(set(collected))

    paths_output = collect_paths(collected)

    header = f"📦 Project Paths Snapshot\nTime: {time.ctime()}\nRoot: {PROJECT_ROOT}\n\n"

    with open(STRUCTURE_FILE, "w", encoding="utf-8") as f:
        f.write(header + paths_output)

    with open(TIMESTAMPED_FILE, "w", encoding="utf-8") as f:
        f.write(header + paths_output)

    save_json_hashes()

    if args.memory:
        diffs = compare_with_last_memory()

        with open(MEMORY_FILE, "w", encoding="utf-8") as mem:
            json.dump({"hashes": file_hashes, "timestamp": timestamp}, mem, indent=2)

        print("🧠 Changes:")
        for k, v in diffs.items():
            if v:
                print(f"{k}: {len(v)}")

    if args.summary:
        print(f"\n📊 Total paths saved: {len(paths_output.splitlines())}")

    cleanup_old_snapshots()

# === CLI ===
def parse_args():
    parser = argparse.ArgumentParser(description="📦 Path Dumper")
    parser.add_argument("--summary", action="store_true")
    parser.add_argument("--memory", action="store_true")
    args = parser.parse_args()

    if not any(vars(args).values()):
        args.summary = args.memory = True

    return args

if __name__ == "__main__":
    args = parse_args()
    write_paths(args)