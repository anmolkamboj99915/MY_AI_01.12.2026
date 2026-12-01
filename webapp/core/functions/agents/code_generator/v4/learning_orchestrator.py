from core.functions.logging.logger import log_info, log_error

try:
    from core.functions.memory.planner_agent_memory.planner_learning.knowledge_store import (
        store_pattern,
        store_mistake
    )
except Exception:
    def store_pattern(*args, **kwargs):
        pass

    def store_mistake(*args, **kwargs):
        pass


class LearningOrchestrator:
    """
    Stage-4 Learning Orchestrator

    Central intelligence hub that:
    - Collects learning from feedback, generation, and expansion
    - Stores structured learning
    - Maintains short-term memory cache
    """

    def __init__(self):
        self._cache = []

    # ---------------------------
    # SAFETY HELPERS
    # ---------------------------

    def _safe_list(self, data):
        if isinstance(data, (list, tuple, set)):
            return list(data)
        return []

    def _safe_dict(self, data):
        return data if isinstance(data, dict) else {}

    def _normalize(self, items):
        return [
            str(i).strip()
            for i in items
            if isinstance(i, str) and i.strip()
        ]

    def _deduplicate(self, items, key_fn):
        seen = set()
        result = []
        for item in items:
            try:
                key = key_fn(item)
            except Exception:
                key = None
            if key and key not in seen:
                seen.add(key)
                result.append(item)
        return result

    # ---------------------------
    # LEARNING EXTRACTION
    # ---------------------------

    def extract_from_feedback(self, feedback, file_path=None):
        try:
            feedback = self._safe_dict(feedback)

            issues = self._normalize(feedback.get("issues", []))
            fixes = self._normalize(feedback.get("fixes", []))
            improvements = self._normalize(feedback.get("improvements", []))
            suggestions = self._normalize(feedback.get("suggestions", []))

            learning = []

            for i in issues:
                learning.append({
                    "type": "mistake",
                    "content": i,
                    "file": file_path,
                    "source": "feedback"
                })

            for f in fixes:
                learning.append({
                    "type": "fix",
                    "content": f,
                    "file": file_path,
                    "source": "feedback"
                })

            for imp in improvements:
                learning.append({
                    "type": "pattern",
                    "content": imp,
                    "file": file_path,
                    "source": "review"
                })

            for s in suggestions:
                learning.append({
                    "type": "pattern",
                    "content": s,
                    "file": file_path,
                    "source": "review"
                })

            return learning[:20]

        except Exception as e:
            log_error(f"[LEARNING] Feedback extraction failed → {e}")
            return []

    # ---------------------------
    # RESULT ANALYSIS
    # ---------------------------

    def analyze_generation_result(self, file_path, code):
        try:
            learning = []

            if not isinstance(code, str) or not code:
                return [{
                    "type": "mistake",
                    "content": "generation returned empty code",
                    "file": file_path,
                    "source": "generator"
                }]

            if len(code) < 50:
                learning.append({
                    "type": "mistake",
                    "content": "generated code too short",
                    "file": file_path,
                    "source": "generator"
                })

            if "import" not in code:
                learning.append({
                    "type": "mistake",
                    "content": "missing imports in generated code",
                    "file": file_path,
                    "source": "generator"
                })

            if "class " in code or "def " in code:
                learning.append({
                    "type": "pattern",
                    "content": "structured code improves quality",
                    "file": file_path,
                    "source": "generator"
                })

            return learning[:10]

        except Exception as e:
            log_error(f"[LEARNING] Result analysis failed → {e}")
            return []

    # ---------------------------
    # EXPANSION LEARNING
    # ---------------------------

    def extract_from_expansion(self, new_files, project_name=None):
        try:
            new_files = self._safe_list(new_files)

            return [
                {
                    "type": "pattern",
                    "content": f"adding {f} improves project completeness",
                    "file": f,
                    "project": project_name,
                    "source": "expansion"
                }
                for f in new_files if isinstance(f, str)
            ][:10]

        except Exception as e:
            log_error(f"[LEARNING] Expansion extraction failed → {e}")
            return []

    # ---------------------------
    # STORE LEARNING
    # ---------------------------

    def store(self, learning_items):
        try:
            items = self._safe_list(learning_items)
            count = 0

            for item in items:
                if not isinstance(item, dict):
                    continue

                content = item.get("content")
                if not content:
                    continue

                item_type = item.get("type")

                if item_type == "mistake":
                    store_mistake(item)
                elif item_type == "pattern":
                    store_pattern(item)
                elif item_type == "fix":
                    store_mistake(item)  # treat fix as resolved mistake for learning

                count += 1

            log_info(f"[LEARNING] Stored → {count}/{len(items)} items")

        except Exception as e:
            log_error(f"[LEARNING] Store failed → {e}")

    # ---------------------------
    # CACHE (SHORT TERM MEMORY)
    # ---------------------------

    def cache(self, items):
        try:
            items = self._safe_list(items)

            # ✅ prevent invalid cache entries
            items = [
                i for i in items
                if isinstance(i, dict) and i.get("content")
            ]

            self._cache.extend(items)

            self._cache = self._deduplicate(
                self._cache,
                key_fn=lambda x: str(x.get("content") if isinstance(x, dict) else "").strip().lower()
            )

            self._cache = self._cache[-50:]

        except Exception as e:
            log_error(f"[LEARNING] Cache failed → {e}")

    def get_recent(self):
        return self._safe_list(self._cache)

    # ---------------------------
    # FULL PIPELINE
    # ---------------------------

    def process(
        self,
        feedback=None,
        file_path=None,
        code=None,
        new_files=None,
        project_name=None
    ):
        try:
            all_learning = []

            if feedback:
                all_learning.extend(
                    self.extract_from_feedback(feedback, file_path)
                )

            if code is not None:
                all_learning.extend(
                    self.analyze_generation_result(file_path, code)
                )

            if new_files:
                all_learning.extend(
                    self.extract_from_expansion(new_files, project_name)
                )

            all_learning = self._deduplicate(
                all_learning,
                key_fn=lambda x: str(x.get("content") if isinstance(x, dict) else "").strip().lower()
            )

            if not all_learning:
                return []

            self.store(all_learning)
            self.cache(all_learning)

            return all_learning

        except Exception as e:
            log_error(f"[LEARNING] Process failed → {e}")
            return []