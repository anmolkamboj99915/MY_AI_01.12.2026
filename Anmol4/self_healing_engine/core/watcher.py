import time
import os
import hashlib

from core.logger import log_info, log_error
from core.multi_file_engine import MultiFileEngine


class Watcher:
    """
    PURPOSE:
    - Monitor directory for changes
    - Auto-trigger self-healing engine

    DESIGN:
    - Hash-based detection (no external deps)
    - Lightweight + reliable
    """

    def __init__(self, root_dir: str, interval: int = 3):
        self.root = root_dir
        self.interval = interval
        self.file_hashes = {}

    # ------------------------
    # MAIN LOOP
    # ------------------------
    def run(self):
        log_info(f"[WATCHER] Watching: {self.root}")

        while True:
            try:
                changed_files = self._scan_changes()

                if changed_files:
                    log_info(f"[WATCHER] Detected {len(changed_files)} changed files")

                    engine = MultiFileEngine(self.root)

                    for path in changed_files:
                        engine._process_file(path)

                time.sleep(self.interval)

            except KeyboardInterrupt:
                log_info("[WATCHER] Stopped by user")
                break

            except Exception as e:
                log_error(f"[WATCHER] Error: {e}")
                time.sleep(self.interval)

    # ------------------------
    # CHANGE DETECTION
    # ------------------------
    def _scan_changes(self):
        changed = []

        for root, _, files in os.walk(self.root):
            for file in files:
                if not file.endswith(".py") or file.endswith("_fixed.py"):
                    continue

                path = os.path.join(root, file)

                try:
                    with open(path, "r", encoding="utf-8") as f:
                        code = f.read()

                    current_hash = self._hash(code)
                    old_hash = self.file_hashes.get(path)

                    if old_hash != current_hash:
                        self.file_hashes[path] = current_hash
                        changed.append(path)

                except Exception:
                    continue

        return changed

    # ------------------------
    # HASH
    # ------------------------
    def _hash(self, code: str) -> str:
        try:
            return hashlib.md5(code.encode("utf-8")).hexdigest()
        except Exception:
            return ""