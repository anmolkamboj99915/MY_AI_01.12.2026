# === BRIDGE FILE ===

from .v2.analyze_file import analyze_file
from .v2.analyze_project import analyze_project
from .v2.import_extract import get_import_modules
from .v2.import_classify import classify_imports
from .v2.debug import debug_analysis

__all__ = [
    "analyze_file",
    "analyze_project",
    "get_import_modules",
    "classify_imports",
    "debug_analysis",
]