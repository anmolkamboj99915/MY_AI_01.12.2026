from core.functions.logging.logger import log_error
import time
import threading


_MAX_RETRIES = 2
_TIMEOUT_SECONDS = 20
_MAX_RESPONSE_SIZE = 2000000
_MAX_PROMPT_SIZE = 50000


def _safe_llm_call(llm, prompt, result_container, lock):
    try:
        response = llm.generate(prompt)
        with lock:
            if not result_container["done"] and not result_container["timed_out"]:
                result_container["response"] = response
                result_container["done"] = True
    except Exception as e:
        with lock:
            if not result_container["done"] and not result_container["timed_out"]:
                result_container["error"] = str(e)
                result_container["done"] = True


def _execute_with_timeout(llm, prompt):
    result_container = {
        "response": None,
        "error": None,
        "done": False,
        "timed_out": False
    }

    lock = threading.Lock()

    thread = threading.Thread(
        target=_safe_llm_call,
        args=(llm, prompt, result_container, lock),
        daemon=True
    )

    thread.start()
    thread.join(_TIMEOUT_SECONDS)

    # first check
    with lock:
        if result_container["done"]:
            return result_container.get("response"), result_container.get("error")

    if thread.is_alive():
        # 🔒 re-check before forcing timeout (race fix)
        with lock:
            if result_container["done"]:
                return result_container.get("response"), result_container.get("error")

            result_container["done"] = True
            result_container["timed_out"] = True
            result_container["response"] = None
            result_container["error"] = "LLM timeout"

        try:
            thread.join(0.1)
        except Exception:
            pass

        return None, "LLM timeout"

    return result_container.get("response"), result_container.get("error")


def _normalize_response(response):
    if isinstance(response, str):
        return response[:_MAX_RESPONSE_SIZE]

    if isinstance(response, dict):
        try:
            code = response.get("code") or response.get("fixed_code")
            if isinstance(code, str):
                return code[:_MAX_RESPONSE_SIZE]

            # structured fallback keys
            for k in ("message", "result"):
                val = response.get(k)
                if isinstance(val, str):
                    return val[:_MAX_RESPONSE_SIZE]

            # 🔒 RESTORED: safe stringify fallback
            response_str = str(response)
            if len(response_str) <= _MAX_RESPONSE_SIZE:
                return response_str

            return None
        except Exception:
            return None

    return None


def _safe_truncate_prompt(prompt):
    if len(prompt) <= _MAX_PROMPT_SIZE:
        return prompt

    truncated = prompt[:_MAX_PROMPT_SIZE]
    last_newline = truncated.rfind("\n")

    if last_newline > 1000:
        return truncated[:last_newline]

    return truncated


def call_llm(llm, prompt, file_path, request_id=None):

    if not llm or not hasattr(llm, "generate") or not callable(llm.generate):
        log_error(f"Invalid or missing LLM → {file_path}", request_id=request_id)
        return None

    if not prompt or not isinstance(prompt, str):
        log_error(f"Invalid prompt → {file_path}", request_id=request_id)
        return None

    prompt = _safe_truncate_prompt(prompt)

    last_error = None

    for attempt in range(_MAX_RETRIES):
        try:
            response, error = _execute_with_timeout(llm, prompt)

            if error:
                err_str = str(error)
                last_error = err_str
                if "timeout" in err_str.lower():
                    raise TimeoutError(err_str)
                raise RuntimeError(err_str)

            normalized = _normalize_response(response)

            if normalized is None:
                last_error = "Invalid LLM response"
                raise ValueError("Invalid LLM response")

            return normalized

        except Exception as e:
            log_error(
                f"LLM fix failed [{file_path}] attempt {attempt+1} → {str(e)[:300]}",
                request_id=request_id
            )

            if attempt == _MAX_RETRIES - 1:
                log_error(
                    f"LLM final failure [{file_path}] → {str(last_error)[:300]}",
                    request_id=request_id
                )
                return None

            time.sleep(1 * (2 ** attempt))

    return None