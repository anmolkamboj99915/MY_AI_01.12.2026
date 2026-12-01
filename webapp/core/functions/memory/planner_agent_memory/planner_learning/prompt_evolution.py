import threading
from datetime import datetime

from core.functions.logging.logger import log_info, log_error


_LOCK = threading.Lock()
_MAX_STORE = 200


class PromptEvolution:

    def __init__(self):
        self.prompt_store = []

    # ---------------------------
    # INTERNAL HELPERS
    # ---------------------------

    def _normalize_prompt(self, prompt):
        if not isinstance(prompt, str):
            return ""
        return prompt.strip().lower()

    def _safe_parse_time(self, ts):
        try:
            return datetime.fromisoformat(ts)
        except Exception:
            return datetime.utcfromtimestamp(0)

    def _deduplicate_store(self):

        best_map = {}

        for entry in self.prompt_store:
            if not isinstance(entry, dict):
                continue

            key = self._normalize_prompt(entry.get("prompt", ""))
            if not key:
                continue

            current_score = entry.get("score", 0)

            if key not in best_map:
                best_map[key] = entry
            else:
                existing = best_map[key]

                # keep best score
                if current_score >= existing.get("score", 0):
                    best_map[key] = entry
                else:
                    # preserve recency if newer
                    existing_time = self._safe_parse_time(existing.get("timestamp"))
                    new_time = self._safe_parse_time(entry.get("timestamp"))

                    if new_time > existing_time:
                        updated = dict(existing)
                        updated["timestamp"] = entry.get("timestamp")
                        best_map[key] = updated

        self.prompt_store = list(best_map.values())

    # ---------------------------
    # STORE PROMPT PERFORMANCE
    # ---------------------------

    def record_prompt(
        self,
        prompt,
        success=True,
        score=None,
        metadata=None
    ):
        try:
            if not isinstance(prompt, str) or not prompt.strip():
                return

            normalized = self._normalize_prompt(prompt)

            entry = {
                "prompt": prompt.strip(),
                "norm": normalized,
                "success": bool(success),
                "score": float(score) if isinstance(score, (int, float)) else (1.0 if success else 0.0),
                "metadata": metadata if isinstance(metadata, dict) else {},
                "timestamp": datetime.utcnow().isoformat()
            }

            with _LOCK:
                self.prompt_store.append(entry)

                # deduplicate
                self._deduplicate_store()

                # cap size
                if len(self.prompt_store) > _MAX_STORE:
                    self.prompt_store = self.prompt_store[-_MAX_STORE:]

            log_info("[PROMPT_EVOLUTION] Prompt recorded")

        except Exception as e:
            log_error(f"[PROMPT_EVOLUTION] Record failed → {e}")

    # ---------------------------
    # GET BEST PROMPT
    # ---------------------------

    def get_best_prompt(self, fallback_prompt=None):
        try:
            with _LOCK:
                valid_entries = [
                    e for e in self.prompt_store
                    if isinstance(e, dict) and isinstance(e.get("prompt"), str)
                ]

                if not valid_entries:
                    return fallback_prompt
                now = datetime.utcnow()

                ranked = sorted(
                    valid_entries,
                    key=lambda x: (
                        x.get("score", 0) * 0.7 +
                        (
                            1 / (
                                (
                                    (now - self._safe_parse_time(x.get("timestamp"))).total_seconds()
                                    if (now - self._safe_parse_time(x.get("timestamp"))).total_seconds() > 0
                                    else float("inf")
                                ) + 1
                            )
                        ) * 0.3
                    ),
                    reverse=True
                )

                best = ranked[0].get("prompt")

                return best if isinstance(best, str) else fallback_prompt

        except Exception as e:
            log_error(f"[PROMPT_EVOLUTION] Get best failed → {e}")
            return fallback_prompt

    # ---------------------------
    # SIMPLE IMPROVEMENT ENGINE
    # ---------------------------

    def evolve_prompt(self, base_prompt, feedback=None):
        """
        Lightweight evolution:
        - inject improvements from feedback
        - reuse best prompt if available
        """

        try:
            if not isinstance(base_prompt, str) or not base_prompt.strip():
                return base_prompt

            best_prompt = self.get_best_prompt(base_prompt)

            if not feedback:
                return best_prompt

            improvements = []

            if isinstance(feedback, dict):
                improvements = feedback.get("improvements", [])

            # avoid re-injecting same block
            if isinstance(best_prompt, str) and "Improvements to include:" in best_prompt:
                return best_prompt

            if not improvements:
                return best_prompt

            if not isinstance(best_prompt, str) or not best_prompt.strip():
                best_prompt = base_prompt

            improvement_text = "\n".join(
                f"- {imp}" for imp in improvements if isinstance(imp, str)
            )

            evolved = f"""
{best_prompt}

# Improvements to include:
{improvement_text}
"""

            return evolved.strip()

        except Exception as e:
            log_error(f"[PROMPT_EVOLUTION] Evolution failed → {e}")
            return base_prompt