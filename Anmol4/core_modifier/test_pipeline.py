from pathlib import Path

from core_modules.v1.runner.run_pipeline import run_pipeline


# =========================
# CONFIG (EDIT IF NEEDED)
# =========================
PROJECT_ROOT = str(Path(__file__).resolve().parent)

# ✅ FIX: correct path_file location
PATH_FILE = str(Path(PROJECT_ROOT) / "project_path.txt")

MEMORY_FILE = str(Path(PROJECT_ROOT) / "core_modules" / "import_memory.json")


def main():
    print("\n===== PIPELINE TEST START =====\n")

    try:
        result = run_pipeline(
            project_root=PROJECT_ROOT,
            path_file=PATH_FILE,
            memory_file=MEMORY_FILE,
            dry_run=True
        )

        if not isinstance(result, dict):
            print("[ERROR] Invalid pipeline result")
            return

        changed_files = result.get("changed_files", [])
        resolutions = result.get("resolutions", {})

        print("\n===== SUMMARY =====")
        print(f"Changed Files: {len(changed_files)}")
        print(f"Modules Processed: {len(resolutions)}")

        for module, items in resolutions.items():
            print(f"\n[MODULE] {module}")
            for res in items:
                print(
                    f"  Line {res.get('lineno')} | "
                    f"{res.get('original')} → {res.get('resolved')}"
                )

        print("\n===== PIPELINE TEST COMPLETE =====\n")

    except Exception as e:
        print(f"[FATAL ERROR] {e}")


if __name__ == "__main__":
    main()