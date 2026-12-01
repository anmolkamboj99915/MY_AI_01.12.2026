# Anmol4 Python tools

This folder groups three independent utilities. There is no shared dependency manifest. Historical backup scripts are excluded from the published tree; use the named entry points below.

## Tools

- `core_modifier\core_modifier.py` analyzes imports and rewrites resolvable module paths. It reads a local `project_path.txt` file next to the script and runs in dry-run mode by default; the path list is intentionally not part of this public source tree.
- `self_healing_engine\main.py` processes Python source with staged analysis, patching, testing, validation, and formatting. Run it from `self_healing_engine` with `python main.py <input_file.py>`, or use `--path-file <paths.txt>` for a path list. `--watch <folder>` starts its watcher mode.
- `autotracker\main.py` launches a Tkinter desktop tracker.

Each tool has different runtime requirements. Install only the dependencies needed by the selected utility, and provide API credentials or local file lists through local configuration rather than committing them.
