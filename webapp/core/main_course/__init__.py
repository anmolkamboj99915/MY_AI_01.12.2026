__all__ = [
    "OPENAI_API_KEY", 
    "MODEL_NAME",
    "JobManager",
    "LLMClient",
    "run_django",
    "run_file",
    "run_generation_job",
]


def __getattr__(name):
    if name == "OPENAI_API_KEY" or name == "MODEL_NAME":
        from .config.config import OPENAI_API_KEY, MODEL_NAME

        values = {
            "OPENAI_API_KEY": OPENAI_API_KEY,
            "MODEL_NAME": MODEL_NAME,
        }
        globals().update(values)
        return values[name]

    if name == "JobManager":
        from .job_manager.job_manager import JobManager

        globals()[name] = JobManager
        return JobManager

    if name == "LLMClient":
        from .llm.llm import LLMClient

        globals()[name] = LLMClient
        return LLMClient

    if name in {"run_django", "run_file"}:
        from .smart_executor.smart_executor import run_django, run_file

        values = {
            "run_django": run_django,
            "run_file": run_file,
        }
        globals().update(values)
        return values[name]

    if name == "run_generation_job":
        from .tasks.tasks import run_generation_job

        globals()[name] = run_generation_job
        return run_generation_job

    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
