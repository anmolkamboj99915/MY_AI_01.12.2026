import inspect
from core.functions.logging.logger import log_info, log_error
from core.functions.memory.project_memory.project_memory import ProjectMemory
from core.functions.utils.code_utils import summarize_code


def generate_code_for_file(
    generator,
    file_path,
    prompt,
    project_context,
    project_root,
    request_id=None
):

    try:
        if not generator or not hasattr(generator, "generate_code"):
            log_error(f"Invalid generator for file → {file_path}", request_id=request_id)
            return ""

        if not isinstance(file_path, str) or not file_path.strip():
            log_error("Invalid file_path provided", request_id=request_id)
            return ""

        if not isinstance(prompt, str):
            prompt = str(prompt or "")

        if not isinstance(project_context, str):
            project_context = str(project_context or "")

        log_info(
            f"Generating code for: {file_path}",
            request_id=request_id
        )

        # ---------------- GENERATE CODE ----------------
        params = list(inspect.signature(generator.generate_code).parameters.keys())

        if "request_id" in params and "project_root" in params:
            code = generator.generate_code(
                file_path,
                prompt,
                project_context=project_context,
                request_id=request_id,
                project_root=project_root
            ) or ""
        else:
            code = generator.generate_code(
                file_path,
                prompt,
                project_context=project_context
            ) or ""

        # ---------------- SAFETY CHECK ----------------
        if not isinstance(code, str):
            code = ""

        # ---------------- MEMORY STORE ----------------
        if code.strip():
            try:
                if not project_root or not isinstance(project_root, str):
                    raise ValueError("Invalid project_root for memory")

                memory = ProjectMemory(project_root)

                summary = summarize_code(file_path, code) or ""

                memory.add_file(
                    file_path=file_path,
                    code=code,
                    summary=summary
                )

                log_info(
                    f"[Memory] Stored → {file_path}",
                    request_id=request_id
                )

            except Exception as e:
                log_error(
                    f"[Memory] Store failed → {e}",
                    request_id=request_id
                )

        return code

    except Exception as e:
        log_error(
            f"Code generation failed [{file_path}] → {e}",
            request_id=request_id
        )
        return ""