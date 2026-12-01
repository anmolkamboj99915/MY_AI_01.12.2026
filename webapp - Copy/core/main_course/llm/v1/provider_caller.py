import requests
from core.functions.logging.logger import logger
from .utils import OPENROUTER_API_KEY, MISTRAL_API_KEY, MODEL_NAME


def call_provider(client, provider, prompt, request_id=None):

    try:

        if provider == "openai":

            r = client.openai_client.responses.create(
                model=MODEL_NAME,
                input=prompt
            )

            try:
                return r.output[0].content[0].text
            except Exception:
                raise ValueError(f"Invalid OpenAI response → {r}")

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
                    "messages": [{"role": "user", "content": prompt}],
                },
                timeout=60
            )

            if r.status_code != 200:
                raise ValueError(f"openrouter API error → {r.status_code} → {r.text}")

            data = r.json()
            content = data.get("choices", [{}])[0].get("message", {}).get("content")

            if not content:
                raise ValueError(f"Invalid response from openrouter → {data}")

            return content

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
                    "messages": [{"role": "user", "content": prompt}],
                },
                timeout=60
            )

            if r.status_code != 200:
                raise ValueError(f"mistral API error → {r.status_code} → {r.text}")

            data = r.json()
            content = data.get("choices", [{}])[0].get("message", {}).get("content")

            if not content:
                raise ValueError(f"Invalid response from mistral → {data}")

            return content

        else:
            raise ValueError(f"Unsupported provider → {provider}")

    except Exception as e:
        logger.error(f"LLM call failed [{provider}] → {e}", extra={"request_id": request_id})
        raise