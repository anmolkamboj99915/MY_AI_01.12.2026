import json
import urllib.request
import urllib.error
import re
import subprocess
import time
from config.settings import Settings
from core.logger import log_error


class OllamaClient:
    """
    PURPOSE:
    - Connect to local Ollama server
    - Generate responses using local LLM

    GUARANTEE:
    - Never raises exception outward
    - Always returns string
    """

    def __init__(self, model: str = None):
        self.url = "http://127.0.0.1:11434/api/generate"
        self.health_url = "http://127.0.0.1:11434/api/tags"
        self.model = model or Settings.OLLAMA_MODEL
        self._ollama_started = False
        self._ensure_ollama_running()

    def _is_ollama_alive(self) -> bool:
        try:
            urllib.request.urlopen(self.health_url, timeout=2)
            return True
        except Exception:
            return False

    def _ensure_ollama_running(self):
        if self._is_ollama_alive():
            return

        if self._ollama_started:
            return

        try:
            log_error("[OLLAMA] Not running. Starting server...")

            self._ollama_started = True  # set BEFORE starting

            subprocess.Popen(
                ["ollama", "serve"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
        except Exception as e:
            log_error(f"[OLLAMA] Auto-start failed: {e}")
            return

        # ✅ FIX: Poll instead of blind sleep
        for _ in range(10):
            if self._is_ollama_alive():
                return
            time.sleep(1)

        log_error("[OLLAMA] Server did not start in time")

    def generate(self, prompt: str) -> str:
        if not prompt:
            return ""

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False
        }

        try:
            # ✅ FIX: keep reliability + smarter retry
            for attempt in range(4):
                try:
                    req = urllib.request.Request(
                        self.url,
                        data=json.dumps(payload).encode("utf-8"),
                        headers={"Content-Type": "application/json"},
                        method="POST"
                    )

                    with urllib.request.urlopen(req, timeout=Settings.LLM_TIMEOUT) as response:
                        raw = response.read().decode("utf-8")

                        if not raw:
                            log_error("[OLLAMA] Empty response")
                            time.sleep(1 + attempt)
                            continue

                        try:
                            result = json.loads(raw)
                        except Exception as e:
                            log_error(f"[OLLAMA] JSON parse failed: {e}")
                            time.sleep(1 + attempt)
                            continue

                        text = result.get("response")

                        if not text:
                            log_error("[OLLAMA] Missing 'response' field")
                            time.sleep(1 + attempt)
                            continue

                        # remove markdown code blocks
                        if text.startswith("```"):
                            text = re.sub(r"^```(?:json|python)?\s*", "", text)
                            text = re.sub(r"\s*```$", "", text).strip()

                        # ✅ robust JSON boundary detection
                        json_start = -1
                        json_end = -1

                        for idx in range(len(text) - 1, -1, -1):
                            if text[idx] in ["]", "}"]:
                                end_char = text[idx]
                                start_char = "[" if end_char == "]" else "{"

                                depth = 0
                                for j in range(idx - 1, -1, -1):
                                    if text[j] == end_char:
                                        depth += 1
                                    elif text[j] == start_char:
                                        depth -= 1

                                        if depth == 0:
                                            candidate = text[j:idx + 1]
                                            try:
                                                parsed = json.loads(candidate)
                                                if isinstance(parsed, (list, dict)):
                                                    json_start = j
                                                    json_end = idx + 1
                                                    break
                                            except Exception:
                                                continue
                                if json_start != -1:
                                    break

                        if json_start >= 0 and json_end > json_start:
                            text = text[json_start:json_end].strip()

                        if not text:
                            log_error("[OLLAMA] Blank response after cleaning")
                            time.sleep(1 + attempt)
                            continue

                        # ✅ direct parse attempt
                        try:
                            parsed = json.loads(text)
                            if isinstance(parsed, list):
                                if len(parsed) == 0:
                                    time.sleep(1 + attempt)
                                    continue
                                return text
                            if isinstance(parsed, dict):
                                return json.dumps([parsed])
                        except Exception:
                            pass

                        # ✅ fallback extraction
                        for i in range(len(text)):
                            if text[i] not in ["[", "{"]:
                                continue

                            start_char = text[i]
                            end_char = "]" if start_char == "[" else "}"

                            depth = 0
                            for j in range(i, len(text)):
                                if text[j] == start_char:
                                    depth += 1
                                elif text[j] == end_char:
                                    depth -= 1

                                    if depth == 0:
                                        candidate = text[i:j + 1]
                                        try:
                                            parsed = json.loads(candidate)
                                            if isinstance(parsed, list):
                                                if len(parsed) == 0:
                                                    time.sleep(1 + attempt)
                                                    continue
                                                return candidate
                                            if isinstance(parsed, dict):
                                                return json.dumps([parsed])
                                        except Exception:
                                            continue

                        log_error("[OLLAMA] No valid JSON array found")

                except urllib.error.HTTPError as e:
                    try:
                        error_body = e.read().decode("utf-8")
                    except Exception:
                        error_body = str(e)

                    log_error(f"[OLLAMA] HTTP {e.code}: {error_body}")

                    time.sleep(1 + attempt)
                    self._ensure_ollama_running()
                    continue

                except Exception as e:
                    log_error(f"[OLLAMA] Attempt {attempt + 1} failed: {e}")

                    # ✅ smarter retry recovery
                    time.sleep(1 + attempt)
                    self._ensure_ollama_running()

        except Exception as e:
            log_error(f"[OLLAMA] Request failed: {e}")

        return ""
    