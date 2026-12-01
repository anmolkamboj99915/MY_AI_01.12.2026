from core.functions.logging.logger import log_error, log_info
import time
import threading


def call_llm(llm, prompt, file_path, request_id=None):

    # ---------------- VALIDATION ----------------
    if not llm or not callable(getattr(llm, "generate", None)):
        log_error(f"Invalid LLM instance → {file_path}", request_id=request_id)
        return None

    if not prompt or not isinstance(prompt, str):
        log_error(f"Invalid prompt → {file_path}", request_id=request_id)
        return None

    # 🔧 Prevent oversized prompt crash
    if len(prompt) > 200000:
        log_error(f"Prompt too large → truncating [{file_path}]", request_id=request_id)
        prompt = prompt[:200000]

    # ---------------- TIMEOUT SAFE CALL ----------------
    def _safe_call(result):
        try:
            result["data"] = llm.generate(prompt)
        except Exception as e:
            result["error"] = e

    max_retries = 2

    for attempt in range(max_retries):

        log_info(
            f"Debugger LLM attempt {attempt+1} → {file_path}",
            request_id=request_id
        )

        result = {"data": None, "error": None}
        thread = threading.Thread(target=_safe_call, args=(result,), daemon=True)

        try:
            thread.start()
            thread.join(20)  # timeout

            if thread.is_alive():
                log_error(
                    f"LLM timeout → {file_path} (thread still running)",
                    request_id=request_id
                )

                if attempt == max_retries - 1:
                    return None

                time.sleep(1 * (attempt + 1))
                continue

            if result.get("error"):
                # ✅ FIX: preserve original exception
                raise result["error"]

            response = result.get("data")

            # preserve OLD behavior: None / empty → return None
            if not response:
                log_error(
                    f"Empty LLM response → {file_path}",
                    request_id=request_id
                )
                return None

            # ---------------- RESPONSE VALIDATION ----------------
            if not isinstance(response, (str, dict)):
                log_error(
                    f"Invalid LLM response type → {type(response)} [{file_path}]",
                    request_id=request_id
                )
                raise ValueError("Invalid LLM response type")

            if isinstance(response, dict) and len(str(response)) > 200000:
                log_error(
                    f"LLM dict response too large → {file_path}",
                    request_id=request_id
                )
                return None

            # ---------------- SAFETY LIMIT ----------------
            if isinstance(response, str) and len(response) > 200000:
                log_error(
                    f"LLM response truncated → {file_path}",
                    request_id=request_id
                )
                response = response[:200000]

            return response

        except Exception as e:
            log_error(
                f"Debugger LLM failed [{file_path}] attempt {attempt+1} → {e}",
                request_id=request_id
            )

            if attempt == max_retries - 1:
                return None

            time.sleep(1 * (attempt + 1))

    return None