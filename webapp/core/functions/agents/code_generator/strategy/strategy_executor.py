from core.functions.logging.logger import log_info, log_error
import os

from .milestone_tracker import MilestoneTracker


class StrategyExecutor:
    """
    Executes planner strategy phases
    """

    def __init__(self, generator=None, project_root=None):
        self.generator = generator
        self.tracker = MilestoneTracker(project_root=project_root)
        self.project_root = project_root

    def _safe_dict(self, data):
        return data if isinstance(data, dict) else {}

    def _safe_list(self, data):
        if isinstance(data, (list, tuple, set)):
            return list(data)
        return []

    def _normalize_lower(self, items):
        return [
            str(i).lower().strip()
            for i in items
            if isinstance(i, str)
        ]

    def execute(self, strategy, project):
        try:
            strategy = self._safe_dict(strategy)
            project = self._safe_dict(project)

            if not strategy:
                log_error("[STRATEGY_EXECUTOR] Empty strategy")
                return False

            next_phase = self.tracker.get_next_phase(strategy)

            if not next_phase:
                log_info("[STRATEGY_EXECUTOR] All phases completed")
                return False

            phase_name = next_phase.get("phase")
            steps = self._safe_list(next_phase.get("steps"))

            if not phase_name or not steps:
                log_error("[STRATEGY_EXECUTOR] Invalid phase data")
                return False

            log_info(f"[STRATEGY_EXECUTOR] Executing → {phase_name}")

            generated_any = False
            generated_files = set()  # ✅ RESTORED

            for step in steps[:10]:
                try:
                    file_path = self._execute_step(step, project)

                    if file_path:
                        generated_any = True
                        generated_files.add(file_path)

                except Exception as e:
                    log_error(f"[STRATEGY_EXECUTOR] Step failed → {step} → {e}")

            # ✅ FIX: only mark if something actually happened
            if generated_any:
                self.tracker.mark_completed(phase_name)

            return generated_any

        except Exception as e:
            log_error(f"[STRATEGY_EXECUTOR] Execution failed → {e}")
            return False

    def _execute_step(self, step, project):
        if not self.generator:
            log_error("[STRATEGY_EXECUTOR] Generator not available")
            return None

        if not isinstance(step, str):
            return None

        step_lower = step.lower()

        file_map = {
            "api": ["routes.py"],
            "route": ["routes.py"],
            "model": ["models.py"],
            "database": ["models.py"],
            "auth": ["auth.py"],
            "authentication": ["auth.py"],
            "service": ["services.py"],
            "config": ["config.py"],
            "test": ["tests/test_main.py"]
        }

        target_files = []

        for key, files in file_map.items():
            if key in step_lower:
                target_files.extend(files)

        if not target_files:
            log_info(f"[STRATEGY_EXECUTOR] No mapping for step → {step}")
            return None

        project_name = project.get("project_name", "")
        features = self._normalize_lower(project.get("features", []))

        context = {
            "features": features,
            "step": step,
            "project_name": project_name
        }

        generated = None

        for file_path in set(target_files):
            try:
                if isinstance(self.project_root, str) and self.project_root.strip():
                    full_path = os.path.join(self.project_root, file_path)
                else:
                    full_path = file_path

                if os.path.exists(full_path):
                    continue

                log_info(f"[STRATEGY_EXECUTOR] Generating → {file_path}")

                result = self.generator.generate_code(
                    file_path=file_path,
                    project_prompt=f"Project: {project_name}",
                    project_context=context,
                    project_root=self.project_root,
                    plan=project
                )

                if not result:
                    log_error(f"[STRATEGY_EXECUTOR] Empty result → {file_path}")
                else:
                    if not generated:  # ✅ FIX (first success)
                        generated = file_path

            except Exception as e:
                log_error(f"[STRATEGY_EXECUTOR] Generation failed → {file_path} → {e}")

        return generated