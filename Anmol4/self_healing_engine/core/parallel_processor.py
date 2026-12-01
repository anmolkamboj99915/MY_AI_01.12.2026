from concurrent.futures import ThreadPoolExecutor, as_completed

from core.multi_file_engine import MultiFileEngine
from core.logger import log_error, log_info
from ai.llm_router import LLMRouter
from threading import Lock


class ParallelProcessor:
    """
    PURPOSE:
    - Run multi-file processing in parallel
    - Improve performance for large codebases (100+ files)

    DESIGN:
    - Uses ThreadPoolExecutor
    - Each worker uses isolated engine but shared router per worker
    """

    def __init__(self, root_dir: str, workers: int = 4):
        self.root = root_dir
        self.workers = workers
        self.shared_engine = MultiFileEngine(self.root)
        self._lock = Lock()

    def run(self, files=None):
        try:
            engine = MultiFileEngine(self.root)
            files = files or engine._collect_files()

            if not files:
                log_error("[PARALLEL] No files found to process")
                return

            log_info(f"[PARALLEL] Processing {len(files)} files with {self.workers} workers")

            with ThreadPoolExecutor(max_workers=self.workers) as executor:
                futures = [
                    executor.submit(self._process_single, path)
                    for path in files
                ]

                for future in as_completed(futures):
                    try:
                        future.result()
                    except Exception as e:
                        log_error(f"[PARALLEL] Worker failed: {e}")

        except Exception as e:
            log_error(f"[PARALLEL] Execution failed: {e}")

    # ------------------ INTERNAL ------------------ #

    def _process_single(self, file_path: str):
        try:
            base = self.shared_engine

            # ✅ create lightweight per-thread engine
            engine = MultiFileEngine(self.root)
            engine.dep_graph = base.dep_graph
            engine.project_memory = base.project_memory
            engine.router = LLMRouter()

            with self._lock:
                engine._process_file(file_path)

            log_info(f"[PARALLEL] Done: {file_path}")

        except Exception as e:
            log_error(f"[PARALLEL] Failed for {file_path}: {e}")
            