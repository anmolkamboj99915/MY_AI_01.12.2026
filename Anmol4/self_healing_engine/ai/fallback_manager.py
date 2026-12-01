from core.logger import log_error, log_info
import json


class FallbackManager:
    """
    PURPOSE:
    - Handle fallback LLM execution
    - Provide clean abstraction for secondary providers

    DESIGN:
    - Accepts fallback client (Ollama for now)
    - Extendable to multiple providers later

    GUARANTEE:
    - Never raises exception
    - Always returns string
    """

    def __init__(self, fallback_client):
        self.client = fallback_client
        self.fail_count = 0
        self.fail_limit = 2

    def handle(self, prompt: str) -> str:
        if not prompt:
            return ""

        try:
            log_info("[FALLBACK] Using fallback client")

            response = self.client.generate(prompt)

            if self._is_valid(response):
                self.fail_count = 0  # reset on success
                return response

            self.fail_count += 1
            log_info(f"[FALLBACK] Invalid response ({self.fail_count})")

        except Exception as e:
            self.fail_count += 1
            log_error(f"[FALLBACK] Execution failed: {e}")

        return ""

    # ------------------ INTERNAL ------------------ #

    def _is_valid(self, response: str) -> bool:
        if not response or not isinstance(response, str):
            return False

        response = response.strip()

        if not response or len(response) < 5:
            return False

        try:
            data = json.loads(response)

            if isinstance(data, list):
                return len(data) > 0

            if isinstance(data, dict):
                return True

            return False

        except Exception:
            return False
    
    def should_force_fallback(self) -> bool:
        """
        If fallback repeatedly failing → signal router to switch strategy
        """
        try:
            return self.fail_count >= self.fail_limit
        except Exception:
            return False