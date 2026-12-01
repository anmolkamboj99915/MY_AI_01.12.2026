from core.functions.logging.logger import log_info, log_error
import threading


class ReviewerBridge:
    """
    Bridge between CodeGenerator and ReviewerAgent
    """

    def __init__(self, agent_bus=None):
        self.agent_bus = agent_bus
        self._using_fallback = False

        # ✅ FIX: fallback with visibility (NOT silent)
        if self.agent_bus is None:
            log_error("[REVIEWER_BRIDGE] No AgentBus → using fallback reviewer")

            self._using_fallback = True

            class _FallbackBus:
                def send(self, agent_name, message, context=None):
                    return {
                        "improvements": ["Reviewer unavailable (fallback active)"],
                        "suggestions": [],
                        "meta": {"fallback": True},
                        "fallback": True
                    }

            self.agent_bus = _FallbackBus()

    def _validate_code(self, code):
        return isinstance(code, str) and bool(code.strip())

    def _safe_send(self, message, context=None, timeout=8):
        if self.agent_bus is None:
            log_error("[REVIEWER_BRIDGE] AgentBus not available")
            return None

        result = {"data": None}

        def target():
            try:
                try:
                    send_fn = self.agent_bus.send
                except Exception as e:
                    log_error(f"[REVIEWER_BRIDGE] Invalid send method → {e}")
                    result["data"] = None
                    return

                try:
                    result["data"] = send_fn("reviewer_agent", message, context)
                except TypeError:
                    try:
                        result["data"] = send_fn("reviewer_agent", message)
                    except TypeError:
                        try:
                            result["data"] = send_fn(message)
                        except Exception as e:
                            log_error(f"[REVIEWER_BRIDGE] All send attempts failed → {e}")
                            result["data"] = None
            except Exception as e:
                result["data"] = None
                log_error(f"[REVIEWER_BRIDGE] Send failed → {e}")

        t = threading.Thread(target=target, daemon=True)
        t.start()
        t.join(timeout)

        if t.is_alive():
            log_error("[REVIEWER_BRIDGE] Timeout waiting for reviewer response")
            return None

        data = result["data"]

        is_fallback = self._using_fallback

        if isinstance(data, dict):
            meta = data.get("meta", {}) if isinstance(data.get("meta"), dict) else {}
            if data.get("fallback") is True or meta.get("fallback") is True:
                is_fallback = True

        self._using_fallback = is_fallback

        if data is None:
            log_error("[REVIEWER_BRIDGE] No data returned from reviewer")
        elif is_fallback:
            log_error("[REVIEWER_BRIDGE] Fallback reviewer used")
        else:
            log_info("[REVIEWER_BRIDGE] Message sent successfully")

        return data

    def review(self, file_path, code, context=None):
        if not self._validate_code(code):
            log_error(f"[REVIEWER_BRIDGE] Invalid code for {file_path}")
            return {
                "improvements": [],
                "suggestions": [],
                "raw": None,
                "meta": {"fallback": True},
                "fallback": True
            }

        message = f"""
Review this code for improvements and best practices:

FILE: {file_path}

CODE:
{code}
""".strip()

        response = self._safe_send(message, context)

        if response is None:
            log_error(f"[REVIEWER_BRIDGE] No response → {file_path}")
            return {
                "improvements": ["Reviewer failed to respond"],
                "suggestions": [],
                "raw": None,
                "meta": {"fallback": True},
                "fallback": True 
            }

        return self._normalize_response(response)

    def _normalize_response(self, response):
        try:
            if isinstance(response, dict):
                meta = response.get("meta", {}) if isinstance(response.get("meta"), dict) else {}

                improvements = response.get("improvements", [])
                suggestions = response.get("suggestions", [])

                if not isinstance(improvements, list):
                    improvements = []
                if not isinstance(suggestions, list):
                    suggestions = []

                fallback_val = False

                if isinstance(response.get("fallback"), bool):
                    fallback_val = response.get("fallback")

                if isinstance(meta.get("fallback"), bool):
                    fallback_val = fallback_val or meta.get("fallback")

                return {
                    "improvements": improvements,
                    "suggestions": suggestions,
                    "raw": response,
                    "meta": meta,
                    "fallback": bool(fallback_val)
                }

            if isinstance(response, str):
                lines = [l.strip() for l in response.split("\n") if l.strip()]
                improvements = []
                suggestions = []

                improvement_keywords = [
                    "improve", "optimize", "better", "refactor",
                    "clean", "performance", "structure", "readability"
                ]

                suggestion_keywords = [
                    "suggest", "recommend", "consider"
                ]

                for line in lines:
                    lower = line.lower()

                    if any(k in lower for k in improvement_keywords):
                        improvements.append(line)
                    elif any(k in lower for k in suggestion_keywords):
                        suggestions.append(line)
                    else:
                        suggestions.append(line)

                lower_full = response.lower()

                is_fallback = "fallback" in lower_full or "unavailable" in lower_full

                return {
                    "improvements": improvements[:10],
                    "suggestions": suggestions[:10],
                    "raw": response,
                    "meta": {"fallback": is_fallback},
                    "fallback": is_fallback
                }

            return {
                "improvements": [], 
                "suggestions": [], 
                "raw": response,
                "meta": {"fallback": False},
                "fallback": False
            }

        except Exception as e:
            log_error(f"[REVIEWER_BRIDGE] Normalize failed → {e}")
            return {
                "improvements": [],
                "suggestions": [],
                "raw": response,
                "meta": {"fallback": False},
                "fallback": False
            }

    def has_major_improvements(self, review_data):
        try:
            if not isinstance(review_data, dict):
                return False

            # ✅ FIX: prevent false retry on fallback
            if review_data.get("fallback"):
                return False

            improvements = review_data.get("improvements", [])
            if not isinstance(improvements, list):
                return False

            strong_keywords = [
                "refactor",
                "optimize",
                "performance",
                "rewrite",
                "architecture",
                "unavailable"
            ]

            for item in improvements:
                if isinstance(item, str):
                    text = item.lower()
                    if any(k in text for k in strong_keywords):
                        return True

            return False

        except Exception as e:
            log_error(f"[REVIEWER_BRIDGE] Improvement check failed → {e}")
            return False

    def extract_learning(self, review_data, file_path=None):
        try:
            if not isinstance(review_data, dict) or review_data.get("fallback"):
                return []

            improvements = review_data.get("improvements", [])
            suggestions = review_data.get("suggestions", [])

            learning = []

            for item in improvements:
                if isinstance(item, str) and item.strip():
                    learning.append({
                        "type": "improvement",
                        "content": item.strip(),
                        "file": file_path or "unknown",
                        "source": "reviewer"
                    })

            for item in suggestions:
                if isinstance(item, str) and item.strip():
                    learning.append({
                        "type": "suggestion",
                        "content": item.strip(),
                        "file": file_path or "unknown",
                        "source": "reviewer"
                    })

            seen = set()
            unique = []

            for item in learning:
                key = (
                    str(item.get("type")),
                    str(item.get("content")).lower()
                )
                if key not in seen:
                    seen.add(key)
                    unique.append(item)

            return unique[:15]

        except Exception as e:
            log_error(f"[REVIEWER_BRIDGE] Learning extraction failed → {e}")
            return []
        