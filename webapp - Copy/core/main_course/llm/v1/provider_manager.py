from openai import OpenAI
from core.functions.logging.logger import logger
from .provider_tester import test_provider

from .utils import OPENAI_API_KEY, OPENROUTER_API_KEY, MISTRAL_API_KEY


def setup_providers():

    providers = []
    openai_client = None

    # OpenAI
    if OPENAI_API_KEY and OPENAI_API_KEY.strip():
        try:
            openai_client = OpenAI(api_key=OPENAI_API_KEY)
            providers.append("openai")
        except Exception as e:
            logger.error(f"OpenAI init failed → {e}")

    # OpenRouter
    if OPENROUTER_API_KEY and OPENROUTER_API_KEY.strip():
        providers.append("openrouter")

    # Mistral
    if MISTRAL_API_KEY and MISTRAL_API_KEY.strip():
        providers.append("mistral")

    if not providers:
        raise ValueError("No providers configured (API keys missing)")

    # Attach providers to client (important fix)
    if openai_client:
        openai_client.providers = providers

    return openai_client, providers


def get_working_provider(client):

    if not client:
        raise ValueError("Client is not initialized")

    if not hasattr(client, "providers") or not client.providers:
        raise ValueError("No providers attached to client")

    working_providers = list(client.providers)

    for provider in working_providers:
        try:
            test_provider(client, provider)
            return provider
        except Exception as e:
            logger.error(f"Provider {provider} unavailable → {e}")

    raise RuntimeError("No working providers available")