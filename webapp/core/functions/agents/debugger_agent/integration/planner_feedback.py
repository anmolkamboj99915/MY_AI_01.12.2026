from core.functions.logging.logger import log_info, log_error

try:
    from core.functions.memory.planner_agent_memory.planner_learning.knowledge_store import (
        store_mistake,
        store_pattern
    )
except Exception:
    def store_mistake(*args, **kwargs):
        pass

    def store_pattern(*args, **kwargs):
        pass


class PlannerFeedback:
    def __init__(self):
        pass

    def process(self, debug_result, project_name=None, file_path=None):
        try:
            if not isinstance(debug_result, dict):
                log_error("[PLANNER_FEEDBACK] Invalid debug_result")
                return []

            errors = debug_result.get("errors", [])
            fixes = debug_result.get("fixes", [])

            if not isinstance(errors, list):
                errors = []
            if not isinstance(fixes, list):
                fixes = []

            learning_items = []
            seen = set()

            # --- Errors → Mistakes ---
            for err in errors:
                content = self._extract_error_content(err)

                if not content or len(content) < 5:
                    continue

                norm = content.lower().strip().replace(".", "").replace(":", "")
                key = ("mistake", norm)

                if key in seen:
                    continue
                seen.add(key)

                item = {
                    "type": "mistake",
                    "content": content,
                    "file": file_path or "unknown",
                    "project": project_name or "unknown",
                    "source": "debugger"
                }

                learning_items.append(item)

                try:
                    store_mistake(item)
                except Exception as e:
                    log_error(f"[PLANNER_FEEDBACK] store_mistake failed → {e}")

                if len(learning_items) >= 20:
                    break

            # --- Fixes → Patterns (paired safely) ---
            for i, fix in enumerate(fixes):
                content = self._extract_fix_content(fix)

                if not content or len(content) < 5:
                    continue

                norm = content.lower().strip().replace(".", "").replace(":", "")
                key = ("pattern", norm)

                if key in seen:
                    continue
                seen.add(key)

                related_error = None
                if i < len(errors):
                    related_error = self._extract_error_content(errors[i])

                item = {
                    "type": "pattern",
                    "content": content,
                    "related_error": related_error or "unknown",
                    "file": file_path or "unknown",
                    "project": project_name or "unknown",
                    "source": "debugger"
                }

                learning_items.append(item)

                try:
                    store_pattern(item)
                except Exception as e:
                    log_error(f"[PLANNER_FEEDBACK] store_pattern failed → {e}")

                if len(learning_items) >= 20:
                    break

            if learning_items:
                log_info(f"[PLANNER_FEEDBACK] Stored {len(learning_items)} learning items")

            return learning_items

        except Exception as e:
            log_error(f"[PLANNER_FEEDBACK] process failed → {e}")
            return []

    def _extract_error_content(self, err):
        try:
            if isinstance(err, dict):
                msg = err.get("message") or err.get("error")
                if isinstance(msg, str):
                    return msg.strip()
            elif isinstance(err, str):
                return err.strip()
        except Exception as e:
            log_error(f"[PLANNER_FEEDBACK] error extract failed → {e}")
        return ""

    def _extract_fix_content(self, fix):
        try:
            if isinstance(fix, dict):
                code = fix.get("fix") or fix.get("code")
                if isinstance(code, str):
                    return code.strip()
            elif isinstance(fix, str):
                return fix.strip()
        except Exception as e:
            log_error(f"[PLANNER_FEEDBACK] fix extract failed → {e}")
        return ""