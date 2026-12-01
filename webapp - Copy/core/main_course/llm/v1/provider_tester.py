import requests
from core.functions.logging.logger import logger
from .utils import OPENROUTER_API_KEY, MISTRAL_API_KEY, MODEL_NAME


def test_provider(client, provider):

    test_prompt = "Respond with: OK"

    try:

        if provider == "openai":

            if not client:
                raise ValueError("OpenAI client missing")

            client.responses.create(
                model=MODEL_NAME,
                input=test_prompt
            )

        elif provider == "openrouter":

            if not OPENROUTER_API_KEY:
                raise ValueError("OPENROUTER_API_KEY missing")

            r = requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": "deepseek/deepseek-chat",
                    "messages": [{"role": "user", "content": test_prompt}],
                },
                timeout=10
            )

            if r.status_code != 200:
                raise RuntimeError(r.text)

            data = r.json()
            if "choices" not in data:
                raise ValueError(f"Invalid response from openrouter → {data}")

        elif provider == "mistral":

            if not MISTRAL_API_KEY:
                raise ValueError("MISTRAL_API_KEY missing")

            r = requests.post(
                "https://api.mistral.ai/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {MISTRAL_API_KEY}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": "mistral-small",
                    "messages": [{"role": "user", "content": test_prompt}],
                },
                timeout=10
            )

            if r.status_code != 200:
                raise RuntimeError(r.text)

            data = r.json()
            if "choices" not in data:
                raise ValueError(f"Invalid response from mistral → {data}")

        else:
            raise ValueError(f"Unsupported provider → {provider}")

    except Exception as e:
        logger.error(f"Provider test failed [{provider}] → {type(e).__name__}: {e}")
        raise