import os
from core.engine import SelfHealingEngine
from core.loop_controller import LoopController
from ai.llm_router import LLMRouter

from utils.file_loader import load_file, save_file, load_paths_file
from core.logger import log_info, log_error
from core.watcher import Watcher
from config.settings import Settings
from core.parallel_processor import ParallelProcessor


def _build_output_path(path: str) -> str:
    """Return the conventional sibling filename for healed source."""
    if not path.endswith(".py"):
        return path + "_fixed.py"

    base = path[:-3]
    return base + "_fixed.py"


def run_engine_on_code(code: str, router=None) -> str:
    """Run the healing pipeline on source text and return its best result.

    If no router is supplied, the configured LLM router is created lazily.
    """
    if not code:
        log_error("[MAIN] Empty input code")
        return ""

    try:
        if router is None:
            router = LLMRouter()

        engine = SelfHealingEngine(code, router)

        loop = LoopController(max_iterations=Settings.MAX_ITERATIONS)

        final_code = loop.run(engine)

        if final_code and final_code != code:
            log_info("[MAIN] Code improved after healing loop")
        else:
            log_info("[MAIN] No effective changes after healing loop")

        return final_code if final_code else code

    except Exception as e:
        log_error(f"[MAIN] Engine failed: {e}")
        return code


def run_engine_on_file(input_path: str, output_path: str = None, router=None):
    """Heal a Python file and write an output only when the source changes."""
    code = load_file(input_path)

    if not code:
        log_error("[MAIN] Failed to load input file")
        return

    log_info(f"[MAIN] Processing file: {input_path}")

    final_code = run_engine_on_code(code, router)

    if not final_code or not final_code.strip():
        log_error("[MAIN] Empty result detected, skipping write")
        return

    # ✅ skip if no change
    if final_code == code:
        log_info("[MAIN] No changes detected, skipping write")
        return

    if not output_path:
        output_path = _build_output_path(input_path)

    success = save_file(output_path, final_code)

    if success:
        log_info(f"[MAIN] Output saved: {output_path}")
    else:
        log_error("[MAIN] Failed to save output")


def run_engine_on_path_file(path_file: str):
    """Process each source path listed in a path file."""
    paths = load_paths_file(path_file)

    if not paths:
        log_error("[MAIN] No valid paths found")
        return

    log_info(f"[MAIN] Processing {len(paths)} files")

    # ✅ USE your designed system
    if len(paths) > 10:
        log_info("[MAIN] Using parallel processor")

        processor = ParallelProcessor(root_dir=os.getcwd())
        processor.run(files=paths)
        return

    router = LLMRouter()

    for index, file_path in enumerate(paths, start=1):
        try:
            log_info(f"[MAIN] Processing ({index}/{len(paths)}): {file_path}")

            output_path = _build_output_path(file_path)

            run_engine_on_file(file_path, output_path, router)

        except Exception as e:
            log_error(f"[MAIN] Failed for {file_path}: {e}")


# ------------------ ENTRY POINT ------------------ #

if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage:")
        print("  python main.py <input_file.py>")
        print("  python main.py --path-file <paths.txt>")
        sys.exit(1)

    if sys.argv[1] == "--path-file":
        if len(sys.argv) != 3:
            print("Usage: python main.py --path-file <paths.txt>")
            sys.exit(1)

        run_engine_on_path_file(sys.argv[2])

    elif sys.argv[1] == "--watch":
        if len(sys.argv) != 3:
            print("Usage: python main.py --watch <folder>")
            sys.exit(1)

        Watcher(sys.argv[2]).run()

    else:
        input_file = sys.argv[1]

        if not input_file.endswith(".py"):
            log_error("[MAIN] Only .py files are supported")
            sys.exit(1)

        output_file = sys.argv[2] if len(sys.argv) > 2 else None

        run_engine_on_file(input_file, output_file)