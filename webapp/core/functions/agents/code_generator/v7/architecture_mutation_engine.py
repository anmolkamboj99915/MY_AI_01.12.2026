import os
import shutil
import time

from core.functions.logging.logger import log_info, log_error

try:
    from ..intelligence.learning_cluster_engine import LearningClusterEngine
except Exception:
    LearningClusterEngine = None
try:
    from .evolution_council import EvolutionCouncil
except Exception:
    EvolutionCouncil = None

class ArchitectureMutationEngine:
    """
    Stage-12: Adaptive Architecture Mutation Engine

    PURPOSE:
    - Analyze architecture weaknesses
    - Propose structural improvements
    - Apply safe architecture mutations

    SAFETY:
    - No core runtime modification
    - Backup before mutation
    - Only controlled transformations
    """

    def __init__(self, base_path=None):
        try:
            self.base_path = base_path or os.getcwd()
        except Exception:
            self.base_path = "."

        try:
            self.cluster_engine = LearningClusterEngine() if LearningClusterEngine else None
        except Exception:
            self.cluster_engine = None
            
        try:
            self.council = EvolutionCouncil() if EvolutionCouncil else None
        except Exception:
            self.council = None

        # 🔒 protected architecture zones
        self.protected_paths = [
            "runtime/queue_manager.py",
            "runtime/autonomous_loop.py",
            "runtime/task_executor.py",
            "runtime/self_modification_engine.py"
        ]
        

    def _safe_str(self, value):
        try:
            return str(value or "").strip()
        except Exception:
            return ""
    # -----------------------------
    # ANALYSIS
    # -----------------------------

    def analyze_architecture(self):
        """
        Identify architecture weaknesses
        """
        try:
            signals = {
                "large_files": [],
                "weak_patterns": False,
                "refactor_candidates": []
            }

            for root, _, files in os.walk(self.base_path):
                for f in files:
                    if not f.endswith(".py"):
                        continue

                    full_path = os.path.join(root, f)

                    try:
                        size = os.path.getsize(full_path)

                        # large file detection (>50KB)
                        if size > 50000:
                            signals["large_files"].append(full_path)

                    except Exception:
                        continue

            if self.cluster_engine:
                clusters = self.cluster_engine.get_top_clusters(limit=3)
                signals["weak_patterns"] = len(clusters) < 2

            signals["refactor_candidates"] = signals["large_files"][:5]

            return signals

        except Exception as e:
            log_error(f"[ARCH_MUTATION] Analysis failed → {e}")
            return {}

    # -----------------------------
    # PLAN GENERATION
    # -----------------------------

    def generate_mutation_plan(self):
        """
        Create mutation plan based on analysis
        """
        try:
            signals = self.analyze_architecture()

            plan = []

            # large file split suggestion
            for file_path in signals.get("large_files", []):
                if not self._is_protected(file_path):
                    plan.append({
                        "action": "split_file",
                        "file": file_path,
                        "reason": "File too large"
                    })

            # weak pattern improvement
            if signals.get("weak_patterns"):
                plan.append({
                    "action": "improve_patterns",
                    "reason": "Weak clustering detected"
                })

            return plan

        except Exception as e:
            log_error(f"[ARCH_MUTATION] Plan generation failed → {e}")
            return []

    # -----------------------------
    # APPLY MUTATIONS (SAFE)
    # -----------------------------

    def apply_mutation(self):
        """
        Apply safe architectural changes
        """
        try:
            plan = self.generate_mutation_plan()

            # 🔥 COUNCIL VALIDATION
            if self.council and hasattr(self.council, "evaluate"):
                decision = self.council.evaluate(plan)

                if not isinstance(decision, dict) or not decision.get("approved"):
                    log_info(f"[ARCH_MUTATION] Rejected by council → {self._safe_str(decision.get('reason'))}")
                    return 0

            applied = 0

            for step in plan:
                action = step.get("action")

                if action == "split_file":
                    if self._split_file(step.get("file")):
                        applied += 1

                elif action == "improve_patterns":
                    log_info("[ARCH_MUTATION] Pattern improvement suggested")

            log_info(f"[ARCH_MUTATION] Applied {applied} mutations")

            return applied

        except Exception as e:
            log_error(f"[ARCH_MUTATION] Apply failed → {e}")
            return 0

    # -----------------------------
    # SAFE OPERATIONS
    # -----------------------------

    def _split_file(self, file_path):
        """
        Very safe file split (non-destructive)
        """
        try:
            if not file_path or self._is_protected(file_path):
                return False

            if not os.path.exists(file_path):
                return False

            with open(file_path, "r", encoding="utf-8") as f:
                content = f.readlines()

            if len(content) < 200:
                return False

            # backup
            backup_path = f"{file_path}.bak_{int(time.time())}"
            shutil.copy(file_path, backup_path)

            midpoint = len(content) // 2

            part1 = content[:midpoint]
            part2 = content[midpoint:]

            base, ext = os.path.splitext(file_path)

            new_file = f"{base}_part2{ext}"

            with open(file_path, "w", encoding="utf-8") as f:
                f.writelines(part1)

            with open(new_file, "w", encoding="utf-8") as f:
                f.writelines(part2)

            log_info(f"[ARCH_MUTATION] Split file → {file_path}")

            return True

        except Exception as e:
            log_error(f"[ARCH_MUTATION] Split failed → {e}")
            return False

    # -----------------------------
    # SAFETY
    # -----------------------------

    def _is_protected(self, file_path):
        try:
            normalized = file_path.replace("\\", "/").lower()

            for p in self.protected_paths:
                if p in normalized:
                    return True

            return False

        except Exception:
            return True