from .main import CodeGenerator

__all__ = ["CodeGenerator"]


def __getattr__(name):
    if name == "CodeGenerator":
        from .main import CodeGenerator
        return CodeGenerator

    raise AttributeError(f"module {__name__} has no attribute {name}")