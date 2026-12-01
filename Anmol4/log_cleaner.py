import os
import shutil
from typing import List, Optional

# === CONFIG ===
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

# 👉 Names to delete (folders or files)
TARGET_NAMES: List[str] = [
    "log_backup", "Anmol", "log_backup_path" "Anmol2", "Anmol3"   # add more if needed
    # "node_modules",
    # "dist",
]

# 👉 Optional: restrict deletion inside specific folders only
# Example: ["webapp", "src"]
TARGET_PARENT_PATHS: Optional[List[str]] = None
# Set to None = apply everywhere (except root)


# === CORE LOGIC ===
def should_target_parent(path: str) -> bool:
    if TARGET_PARENT_PATHS is None:
        return True

    rel = os.path.relpath(path, PROJECT_ROOT)
    parts = rel.split(os.sep)
    return any(p in TARGET_PARENT_PATHS for p in parts)


def cleanup():
    print(f"🧹 Cleaning inside: {PROJECT_ROOT}")

    for dirpath, dirnames, filenames in os.walk(PROJECT_ROOT):

        # ❌ Skip root level deletion
        if os.path.abspath(dirpath) == os.path.abspath(PROJECT_ROOT):
            continue

        if not should_target_parent(dirpath):
            continue

        # === DELETE FOLDERS ===
        for dirname in list(dirnames):
            if dirname in TARGET_NAMES:
                full_path = os.path.join(dirpath, dirname)

                try:
                    shutil.rmtree(full_path)
                    print(f"🗑️ Deleted folder: {full_path}")
                except Exception as e:
                    print(f"⚠️ Failed to delete folder: {full_path} → {e}")

        # === DELETE FILES ===
        for filename in filenames:
            if filename in TARGET_NAMES:
                full_path = os.path.join(dirpath, filename)

                try:
                    os.remove(full_path)
                    print(f"🗑️ Deleted file: {full_path}")
                except Exception as e:
                    print(f"⚠️ Failed to delete file: {full_path} → {e}")


# === RUN ===
if __name__ == "__main__":
    cleanup()