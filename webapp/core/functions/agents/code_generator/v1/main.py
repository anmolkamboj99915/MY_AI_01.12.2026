from core.functions.agents.knowledge_agent.knowledge_agent import KnowledgeAgent
from core.functions.logging.logger import log_info, log_error
from core.functions.memory.project_memory.project_memory import ProjectMemory

import time
import threading

from .knowledge import fetch_knowledge
from .prompt_builder import build_prompt
from .response_handler import handle_response


_MAX_LLM_THREADS = 10
_llm_semaphore = threading.Semaphore(_MAX_LLM_THREADS)


def _llm_call_with_timeout(llm, prompt, timeout=20, request_id=None, job_id=None):
    result = {"data": None, "error": None}

    def target():
        try:
            try:
                result["data"] = llm.generate(prompt, timeout=timeout)
            except TypeError:
                result["data"] = llm.generate(prompt)
        except Exception as e:
            result["error"] = e
            
    t = threading.Thread(target=target, daemon=True)

    acquired = _llm_semaphore.acquire(timeout=timeout)
    if not acquired:
        return "__TIMEOUT__"

    try:
        t.start()
        t.join(timeout)

        if t.is_alive():
            log_error(
                "LLM thread timeout - possible resource leak",
                request_id=request_id,
                job_id=job_id
            )
            try:
                t.join(0.1)
            except Exception:
                pass
            return "__TIMEOUT__"

        if result["error"]:
            raise result["error"]

        return result["data"]

    finally:
        _llm_semaphore.release()


class CodeGenerator:

    def __init__(self, llm):
        if not hasattr(llm, "generate"):
            raise ValueError("Invalid LLM: missing generate() method")

        self.llm = llm
        self.knowledge_agent = KnowledgeAgent()

    def generate_code(
        self,
        file_path,
        project_prompt,
        project_context="",
        request_id=None,
        job_id=None,
        project_root=None
    ):

        log_info(
            f"Generating code → {file_path}",
            request_id=request_id,
            job_id=job_id
        )

        previous_context = ""

        if project_root is not None:
            try:
                if not project_root or not isinstance(project_root, str):
                    raise ValueError("Invalid project_root for memory")

                memory = ProjectMemory(project_root)
                previous_context = memory.get_context()

                if not isinstance(previous_context, str):
                    previous_context = ""

                if len(previous_context) > 5000:
                    previous_context = previous_context[:5000]

                if previous_context:
                    log_info(
                        f"Memory context injected ({len(previous_context)} chars)",
                        request_id=request_id,
                        job_id=job_id
                    )

            except Exception as e:
                log_error(
                    f"Memory context load failed → {e}",
                    request_id=request_id,
                    job_id=job_id
                )

        knowledge = fetch_knowledge(
            self.knowledge_agent,
            file_path,
            project_prompt,
            project_context,
            request_id
        )

        # if isinstance(knowledge, str) and len(knowledge) > 3000:
        #     knowledge = knowledge[:3000]

        if knowledge:
            log_info(
                f"Knowledge fetched for {file_path}",
                request_id=request_id,
                job_id=job_id
            )

        prompt = build_prompt(
            file_path,
            project_prompt,
            project_context,
            knowledge,
            previous_context
        )

        if not prompt or not isinstance(prompt, str) or not prompt.strip():
            log_error(
                f"Invalid prompt for {file_path}",
                request_id=request_id,
                job_id=job_id
            )
            raise ValueError("Prompt generation failed")

        if len(prompt) > 12000:
            log_error("Prompt too large, truncating", request_id=request_id, job_id=job_id)

            if "OUTPUT RULES" in prompt:
                parts = prompt.split("OUTPUT RULES", 1)
                head = parts[0][:10000]
                tail = "OUTPUT RULES" + parts[1]
                prompt = head + tail
            else:
                prompt = prompt[:12000]

        log_info(
            f"Prompt built for {file_path}",
            request_id=request_id,
            job_id=job_id
        )

        max_retries = 2
        response = ""

        for attempt in range(max_retries):
            try:
                modified_prompt = prompt

                if attempt > 0:
                    retry_block = f"""
IMPORTANT:
- Previous attempt FAILED due to invalid output
- Return ONLY executable code
- DO NOT include explanations
- DO NOT include markdown
- Ensure imports + full implementation
- Output must be directly runnable
# retry_attempt={attempt} time={time.time()}
"""

                if knowledge:
                    retry_block += f"\n\nRE-APPLY THIS KNOWLEDGE STRICTLY:\n{knowledge[:1500]}"

                modified_prompt += retry_block

                start = time.time()

                response = _llm_call_with_timeout(
                    self.llm,
                    modified_prompt,
                    request_id=request_id,
                    job_id=job_id
                )

                duration = time.time() - start

                log_info(
                    f"LLM response time: {duration:.2f}s",
                    request_id=request_id,
                    job_id=job_id
                )

                if response == "__TIMEOUT__":
                    raise TimeoutError("LLM call timeout")

                if not isinstance(response, (str, dict)):
                    try:
                        response = str(response)
                    except Exception:
                        raise ValueError("Invalid LLM response type")

                if not response:
                    raise ValueError("Empty LLM response")

                break

            except Exception as e:
                log_error(
                    f"LLM generation failed [{file_path}] attempt {attempt+1} → {e}",
                    request_id=request_id,
                    job_id=job_id,
                    exc=e
                )

                if attempt == max_retries - 1:
                    raise

                time.sleep(1)

        result = handle_response(response, file_path, request_id, job_id)

        if not result or not isinstance(result, str):
            log_error(
                f"Invalid generated code for {file_path}",
                request_id=request_id,
                job_id=job_id
            )
            raise ValueError(f"Code generation failed for {file_path}")

        return result