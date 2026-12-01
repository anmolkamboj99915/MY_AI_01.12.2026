from core.functions.logging.logger import log_info, log_error


class AdaptiveStrategy:
    """
    Stage-4 Adaptive Strategy Engine

    Purpose:
    - Dynamically adjust generation strategy based on:
        - feedback results
        - learning signals
        - project structure
        - failure patterns

    This DOES NOT replace StrategyExecutor.
    It ENHANCES it with intelligence.

    Output:
    - refined strategy
    - adjusted priorities
    """

    def __init__(self):
        pass

    # ---------------------------
    # SAFETY HELPERS
    # ---------------------------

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
            if isinstance(i, str) and i.strip()
        ]

    def _deduplicate(self, items):
        seen = set()
        result = []
        for item in items:
            key = str(item).lower().strip()
            if key and key not in seen:
                seen.add(key)
                result.append(item)
        return result

    # ---------------------------
    # ANALYZE FAILURES
    # ---------------------------

    def analyze_feedback(self, feedback_map):
        """
        Extract strategy signals from feedback
        """
        try:
            feedback_map = self._safe_dict(feedback_map)

            signals = {
                "retry_files": [],
                "critical_issues": 0,
                "improvement_needed": False
            }

            for file_path, feedback in feedback_map.items():
                if not isinstance(feedback, dict):
                    continue

                if feedback.get("retry_required"):
                    signals["retry_files"].append(file_path)

                issues = feedback.get("issues", [])
                if isinstance(issues, list):
                    for issue in issues:
                        if not isinstance(issue, str):
                            continue
                        text = issue.lower()

                        if any(k in text for k in [
                            "error", "exception", "failed",
                            "undefined", "syntax"
                        ]):
                            signals["critical_issues"] += 1

                improvements = feedback.get("improvements", [])
                if isinstance(improvements, list) and improvements:
                    signals["improvement_needed"] = True

            signals["retry_files"] = self._deduplicate(signals["retry_files"])

            return signals

        except Exception as e:
            log_error(f"[ADAPTIVE_STRATEGY] Feedback analysis failed → {e}")
            return {
                "retry_files": [],
                "critical_issues": 0,
                "improvement_needed": False
            }

    # ---------------------------
    # ANALYZE PROJECT STATE
    # ---------------------------

    def analyze_project(self, plan):
        """
        Detect structural weaknesses
        """
        try:
            plan = self._safe_dict(plan)

            files = self._safe_list(plan.get("files"))
            metadata = self._safe_dict(plan.get("metadata"))

            features = self._normalize_lower(metadata.get("features", []))

            signals = {
                "missing_core": [],
                "complex_project": False
            }

            file_names = [str(f).lower() for f in files if isinstance(f, str)]

            def has_file(keyword):
                return any(keyword in f for f in file_names)

            # core structure checks
            if "api" in features:
                if not has_file("routes"):
                    signals["missing_core"].append("routes")

            if "database" in features or "db" in features:
                if not has_file("model"):
                    signals["missing_core"].append("models")

            if len(file_names) > 25:
                signals["complex_project"] = True

            signals["missing_core"] = self._deduplicate(signals["missing_core"])

            return signals

        except Exception as e:
            log_error(f"[ADAPTIVE_STRATEGY] Project analysis failed → {e}")
            return {
                "missing_core": [],
                "complex_project": False
            }

    # ---------------------------
    # BUILD ADAPTIVE STRATEGY
    # ---------------------------

    def build(self, base_strategy, feedback_map=None, plan=None):
        """
        Modify strategy dynamically
        """
        try:
            strategy = self._safe_dict(base_strategy)
            feedback_map = self._safe_dict(feedback_map)
            plan = self._safe_dict(plan)

            feedback_signals = self.analyze_feedback(feedback_map)
            project_signals = self.analyze_project(plan)

            new_strategy = dict(strategy)

            order = self._safe_list(new_strategy.get("order"))

            # ---------------------------
            # PRIORITY: FIX PHASE
            # ---------------------------
            if feedback_signals["critical_issues"] > 0:
                if "fix_phase" not in order:
                    order.insert(0, "fix_phase")

                phase = self._safe_list(new_strategy.get("fix_phase"))
                for f in feedback_signals["retry_files"]:
                    phase.append(f"fix {f}")
                new_strategy["fix_phase"] = phase

            # ---------------------------
            # IMPROVEMENT PHASE
            # ---------------------------
            if feedback_signals["improvement_needed"]:
                if "improvement_phase" not in order:
                    order.append("improvement_phase")

                phase = self._safe_list(new_strategy.get("improvement_phase"))
                phase.append("apply improvements")
                new_strategy["improvement_phase"] = phase

            # ---------------------------
            # STRUCTURE PHASE
            # ---------------------------
            if project_signals["missing_core"]:
                if "structure_phase" not in order:
                    order.insert(0, "structure_phase")

                phase = self._safe_list(new_strategy.get("structure_phase"))
                for item in project_signals["missing_core"]:
                    phase.append(f"add {item}")
                new_strategy["structure_phase"] = phase

            # ---------------------------
            # COMPLEX PROJECT HANDLING
            # ---------------------------
            if project_signals["complex_project"]:
                if "refactor_phase" not in order:
                    order.append("refactor_phase")

                phase = self._safe_list(new_strategy.get("refactor_phase"))
                phase.append("refactor large structure")
                new_strategy["refactor_phase"] = phase

            # cleanup
            keys = list(new_strategy.keys())
            for key in keys:
                if key == "order":
                    continue
                new_strategy[key] = self._deduplicate(
                    self._safe_list(new_strategy.get(key))
                )
            new_strategy["order"] = self._deduplicate(order)

            log_info("[ADAPTIVE_STRATEGY] Strategy adapted")

            return new_strategy

        except Exception as e:
            log_error(f"[ADAPTIVE_STRATEGY] Build failed → {e}")
            return base_strategy

    # ---------------------------
    # LIGHTWEIGHT MODE
    # ---------------------------

    def quick_adjust(self, plan, feedback_map):
        """
        Fast minimal adjustment for runtime usage
        """
        try:
            signals = self.analyze_feedback(feedback_map)
            project_signals = self.analyze_project(plan)

            hints = []

            if signals["critical_issues"] > 0:
                hints.append("prioritize fixing errors")

            if signals["retry_files"]:
                hints.append("retry failed files")

            if signals["improvement_needed"]:
                hints.append("apply improvements")

            if project_signals["missing_core"]:
                hints.append("add missing core structure")

            if project_signals["complex_project"]:
                hints.append("refactor large project")
                
            return hints[:5]

        except Exception as e:
            log_error(f"[ADAPTIVE_STRATEGY] Quick adjust failed → {e}")
            return []