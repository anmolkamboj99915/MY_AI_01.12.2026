from core.functions.logging.logger import logger

from .provider_manager import setup_providers, get_working_provider
from .retry_handler import call_with_retry


class LLMClient:

    def __init__(self):

        self.openai_client, self.providers = setup_providers()

        # ensure providers list consistency
        self.providers = list(self.providers or [])

        if not self.providers:
            logger.critical("No API providers configured")
            raise RuntimeError("No API providers configured")

        # expose OpenAI responses client safely
        self.responses = self.openai_client.responses if self.openai_client else None

        logger.info(f"Available providers: {self.providers}")

        self.current_provider = get_working_provider(self)

        logger.info(f"Using provider: {self.current_provider}")

    # --------------------------------------------------

    def generate(self, prompt, request_id=None):

        if not prompt or not isinstance(prompt, str):
            raise ValueError("Invalid prompt")

        try:
            return call_with_retry(self, self.current_provider, prompt, request_id)

        except Exception as e:

            logger.error(f"{self.current_provider} failed → {e}")

            logger.warning(f"Removing failed provider: {self.current_provider}")
            self.providers = [p for p in self.providers if p != self.current_provider]

            if not self.providers:
                logger.critical("All providers failed")
                raise RuntimeError("All providers failed")

            self.current_provider = get_working_provider(self)

            logger.info(f"Switched to provider: {self.current_provider}")

            try:
                return call_with_retry(self, self.current_provider, prompt, request_id)
            except Exception as e:
                logger.critical(f"All retries failed → {e}")
                raise