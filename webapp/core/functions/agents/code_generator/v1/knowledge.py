from core.functions.logging.logger import log_error, log_info
import threading
import inspect

_MAX_THREADS = 20
_semaphore = threading.Semaphore(_MAX_THREADS)


def _safe_fetch(agent, query, timeout=5, request_id=None):
    method = getattr(agent, "get_relevant_knowledge", None)

    if not callable(method):
        log_error("Knowledge agent missing callable method", request_id=request_id)
        return ""

    result = {"data": ""}

    def target():
        try:
            data = method(
                user_prompt=query,
                request_id=request_id,
                project_context=""
            )

            if inspect.isawaitable(data):
                log_error("Async knowledge method not supported", request_id=request_id)
                data = ""

            result["data"] = data

        except Exception as e:
            log_error(f"Knowledge agent error → {e}", request_id=request_id)
            result["data"] = ""

    t = threading.Thread(target=target, daemon=True)

    acquired = _semaphore.acquire(timeout=timeout)
    if not acquired:
        log_error("Semaphore acquire timeout in knowledge fetch", request_id=request_id)
        return "__TIMEOUT__"

    try:
        t.start()
        t.join(timeout)

        if t.is_alive():
            log_error(
                f"[TIMEOUT] Knowledge fetch timeout → query length {len(query) if isinstance(query, str) else 0}",
                request_id=request_id
            )
            try:
                t.join(0.1)
            except Exception:
                pass
            return "__TIMEOUT__"

        data = result.get("data", "")

        if data is None:
            data = ""

        if isinstance(data, str):
            return data

        try:
            return str(data)
        except Exception:
            return ""
    finally:
        if acquired:
            _semaphore.release()


def fetch_knowledge(knowledge_agent, file_path, project_prompt, project_context, request_id=None):

    if not knowledge_agent:
        log_error("Knowledge agent is missing", request_id=request_id)
        return ""

    safe_file = str(file_path or "")[:300]
    safe_prompt = str(project_prompt or "")[:1000]
    safe_context = str(project_context or "")[:1500]

    query = f"""
TASK: Generate production-ready code

FILE: {safe_file}

USER INTENT:
{safe_prompt}

PROJECT CONTEXT:
{safe_context}

REQUIREMENTS:
- return correct implementation
- include necessary imports
- follow best practices
- avoid common errors
""".strip()

    if not query or not isinstance(query, str):
        log_error("Empty knowledge query", request_id=request_id)
        return ""

    knowledge = ""

    try:
        knowledge = _safe_fetch(knowledge_agent, query, request_id=request_id)

        if knowledge == "__TIMEOUT__":
            log_error("Retrying knowledge fetch after timeout", request_id=request_id)
            knowledge = _safe_fetch(knowledge_agent, query, timeout=3, request_id=request_id)

        if knowledge == "__TIMEOUT__":
            raise TimeoutError("Knowledge fetch timeout")

        if knowledge:
            log_info(
                f"Knowledge fetched successfully (len={len(knowledge)})",
                request_id=request_id
            )
        else:
            raise ValueError("Empty knowledge response")

    except Exception as e:
        log_error(
            f"Knowledge retrieval failed → {e} | query_len={len(query) if isinstance(query, str) else 0}",
            request_id=request_id
        )

        try:
            fallback_query = (safe_prompt or safe_context or safe_file).strip()

            if (
                not fallback_query
                or fallback_query.strip() == query.strip()
                or fallback_query in query
            ):
                log_error(
                    "Fallback skipped (invalid or duplicate query)",
                    request_id=request_id
                )
                return ""

            knowledge = _safe_fetch(knowledge_agent, fallback_query, request_id=request_id)

            if knowledge == "__TIMEOUT__":
                log_error("Fallback knowledge timeout", request_id=request_id)
                return ""

            if knowledge:
                log_info("Fallback knowledge retrieval used", request_id=request_id)
            else:
                log_error(
                    "Fallback knowledge returned empty result",
                    request_id=request_id
                )

        except Exception as fallback_error:
            log_error(
                f"Fallback knowledge retrieval failed → {fallback_error}",
                request_id=request_id
            )
            return ""

    if not isinstance(knowledge, str):
        try:
            knowledge = str(knowledge or "")
        except Exception:
            knowledge = ""

    if knowledge:
        knowledge = knowledge.strip()[:3000]

    if not knowledge:
        log_error("Final knowledge empty after all attempts", request_id=request_id)

    return knowledge