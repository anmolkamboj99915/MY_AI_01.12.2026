from core.logger import log_error, log_info
from ai.ollama_client import OllamaClient
from ai.fallback_manager import FallbackManager
import json


class LLMRouter:
    """
    PURPOSE:
    - Route requests to Ollama (primary) with fallback support

    GUARANTEE:
    - NEVER raises exception to caller
    - ALWAYS returns string
    """

    def __init__(self):
        self.ollama = OllamaClient()
        self.fallback = FallbackManager(OllamaClient())
        self.primary_fail_count = 0
        self.primary_fail_limit = 2
        self.force_fallback = False

    def generate(self, prompt: str) -> str:
        if not prompt:
            return ""

        # ------------------ PRIMARY: OLLAMA ------------------ #
        if not self.force_fallback:
            try:
                log_info("[LLM] Using Ollama")

                response = self.ollama.generate(prompt)

                if self._is_valid(response):
                    self.primary_fail_count = 0
                    self.force_fallback = False
                    if isinstance(response, dict):
                        return json.dumps([response])

                    if isinstance(response, list):
                        return json.dumps(response)

                    try:
                        parsed = json.loads(response)
                        if isinstance(parsed, dict):
                            return json.dumps([parsed])
                        if isinstance(parsed, list):
                            return json.dumps(parsed)
                    except Exception:
                        pass

                    return ""

                self.primary_fail_count += 1
                log_info(f"[LLM] Invalid response from Ollama ({self.primary_fail_count})")

                if self.primary_fail_count >= self.primary_fail_limit:
                    self.force_fallback = True

            except Exception as e:
                self.primary_fail_count += 1
                log_error(f"[LLM] Ollama failed ({self.primary_fail_count}): {e}")

                if self.primary_fail_count >= self.primary_fail_limit:
                    self.force_fallback = True
        else:
            log_info("[LLM] Forced fallback mode active")

        # ------------------ FALLBACK ------------------ #
        try:
            log_info("[LLM] Trying fallback...")

            fallback_response = self.fallback.handle(prompt)

            if self._is_valid(fallback_response):
                self.force_fallback = False  # recovery
                # 🧠 reset primary failure slowly (recovery)
                if self.primary_fail_count > 0:
                    self.primary_fail_count -= 1

                if isinstance(fallback_response, dict):
                    return json.dumps([fallback_response])

                if isinstance(fallback_response, list):
                    return json.dumps(fallback_response)

                try:
                    parsed = json.loads(fallback_response)
                    if isinstance(parsed, dict):
                        return json.dumps([parsed])
                    if isinstance(parsed, list):
                        return json.dumps(parsed)
                except Exception:
                    pass

                return ""

            log_error("[LLM] Fallback returned invalid response")

        except Exception as e:
            log_error(f"[LLM] Fallback failed: {e}")

        # ------------------ FINAL SAFE RETURN ------------------ #
        log_info("[LLM] No valid response. Returning empty string.")
        return ""

    # ------------------ INTERNAL ------------------ #

    def _is_valid(self, response) -> bool:
        if not response:
            return False

        # ✅ HANDLE dict/list directly
        if isinstance(response, (dict, list)):
            parsed = response
        elif isinstance(response, str):
            response = response.strip()

            if len(response) < 5:
                return False

            try:
                parsed = json.loads(response)
            except Exception:
                return False
        else:
            return False

        # ✅ accept both dict and list
        if isinstance(parsed, list):
            return len(parsed) > 0

        if isinstance(parsed, dict):
            return len(parsed.keys()) > 0

        return False        
