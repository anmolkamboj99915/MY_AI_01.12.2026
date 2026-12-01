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
    if name not in __all__:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

    from . import main_course

    value = getattr(main_course, name)
    globals()[name] = value
    return value
