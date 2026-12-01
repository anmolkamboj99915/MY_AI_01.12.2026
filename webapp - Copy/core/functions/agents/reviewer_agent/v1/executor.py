from core.functions.logging.logger import log_error


def call_llm(llm, prompt, file_path, request_id=None):

    if not llm or not hasattr(llm, "generate"):
        log_error(f"Invalid LLM instance [{file_path}]", request_id=request_id)
        return ""

    if not isinstance(prompt, str):
        prompt = str(prompt or "")

    try:
        response = llm.generate(prompt)

        if not isinstance(response, str):
            response = str(response or "")

        return response or ""

    except Exception as e:
        log_error(
            f"Reviewer LLM failed [{file_path}] → {e}",
            request_id=request_id
        )
        return ""