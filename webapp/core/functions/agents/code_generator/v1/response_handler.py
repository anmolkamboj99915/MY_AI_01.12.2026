import re
from core.functions.logging.logger import log_error, log_info

CODE_BLOCK_RE = re.compile(r"```(?:[\w+-]*)\s*([\s\S]*?)```")


def _is_valid_python(code):
    try:
        compile(code, "<generated>", "exec")
        return True
    except Exception:
        return False


def handle_response(response, file_path, request_id=None, job_id=None):

    if isinstance(response, dict):
        if not response.get("text") and not response.get("content"):
            log_error(
                f"LLM response missing expected keys → type={type(response)} keys={list(response.keys())[:5] if hasattr(response, 'keys') else []}",
                request_id=request_id,
                job_id=job_id
            )

        choices = response.get("choices")
        first_choice = (
            choices[0]
            if isinstance(choices, list) and len(choices) > 0 and isinstance(choices[0], dict)
            else {}
        )

        response_text = (
            (response.get("text") if isinstance(response.get("text"), str) else None)
            or (response.get("content") if isinstance(response.get("content"), str) else None)
            or (response.get("output") if isinstance(response.get("output"), str) else None)
            or (response.get("data") if isinstance(response.get("data"), str) else None)
            or (
                response.get("message", {}).get("content")
                if isinstance(response.get("message"), dict)
                else None
            )
            or (
                first_choice.get("message", {}).get("content")
                if isinstance(first_choice.get("message"), dict)
                else None
            )
            or (
                first_choice.get("delta", {}).get("content")
                if isinstance(first_choice.get("delta"), dict)
                else None
            )
            or ""
        )

    elif isinstance(response, str):
        response_text = response
    else:
        log_error(
            f"Unexpected LLM response type → {type(response)}",
            request_id=request_id,
            job_id=job_id
        )
        return ""

    if not isinstance(response_text, str):
        response_text = str(response_text or "")

    MAX_RESPONSE = 20000
    if len(response_text) > MAX_RESPONSE:
        log_info(
            f"Response truncated from {len(response_text)} to {MAX_RESPONSE} → possible incomplete code",
            request_id=request_id,
            job_id=job_id
        )
        response_text = response_text[:MAX_RESPONSE]

    if not response_text.strip():
        log_error(
            f"Empty response from LLM → {file_path}",
            request_id=request_id,
            job_id=job_id
        )
        return ""

    if "```" in response_text and response_text.count("```") <= 20:
        code_blocks = CODE_BLOCK_RE.findall(response_text[:15000])
    else:
        code_blocks = []

    if code_blocks and all(len(b.strip()) < 3 for b in code_blocks):
        code_blocks = []

    if code_blocks:
        code = max(code_blocks, key=lambda x: len(x.strip())).strip()
    else:
        code = response_text.strip()

    if not code or len(code.strip()) < 5:
        log_error(
            f"Code extraction failed, using raw fallback → {file_path}",
            request_id=request_id,
            job_id=job_id
        )
        code = response_text.strip()

    code = re.sub(r"```[\w+-]*", "", code)
    code = code.replace("```", "")
    code = code.strip()
    code = code.replace("\r\n", "\n").replace("\r", "\n")

    lower_code = code.strip().lower()
    if any(x in lower_code[:80] for x in [
        "here is", "here's", "this is", "the following",
        "sure", "certainly", "below is", "below is the",
        "following is", "implementation"
    ]):
        # strip leading explanation instead of rejecting
        split_index = code.lower().find("\n")
        if split_index != -1:
            code = code[split_index:].strip()

    if not code:
        log_error(
            f"Generated code invalid → {file_path}",
            request_id=request_id,
            job_id=job_id
        )
        return ""

    if len(code) < 5:
        log_error(
            f"Generated code too short → {file_path}",
            request_id=request_id,
            job_id=job_id
        )
        return ""

    sample = code[:1000]

    if len(set(sample)) < 5 or (len(sample) > 50 and len(sample[:20]) >= 5 and sample.count(sample[:20]) > 10):
        log_error(
            f"Generated code appears repetitive/invalid → {file_path}",
            request_id=request_id,
            job_id=job_id
        )
        return ""

    if any(ord(c) < 32 and c not in ("\n", "\t") for c in code[:5000]):
        log_error(
            f"Generated code contains invalid control chars → {file_path}",
            request_id=request_id,
            job_id=job_id
        )
        return ""

    if any(len(line) > 2000 for line in code[:20000].split("\n")[:2000]):
        log_error(
            f"Generated code contains excessively long lines → {file_path}",
            request_id=request_id,
            job_id=job_id
        )
        return ""

    if not any(x in code for x in [
        "import ", "def ", "class ", "=",
        "{", "}", "(", ")", "[", "]", ":"
    ]):
        log_error(
            f"Code structure suspicious → {file_path}",
            request_id=request_id,
            job_id=job_id
        )

    if not _is_valid_python(code):
        if any(x in code for x in ["def ", "class ", "import "]):
            log_info(
                f"Non-critical syntax issue allowed → {file_path}",
                request_id=request_id,
                job_id=job_id
            )
        else:
            log_error(
                f"Generated code syntax invalid → {file_path}",
                request_id=request_id,
                job_id=job_id
            )
            return ""

    log_info(
        f"Code generated successfully → {file_path}",
        request_id=request_id,
        job_id=job_id
    )

    return code