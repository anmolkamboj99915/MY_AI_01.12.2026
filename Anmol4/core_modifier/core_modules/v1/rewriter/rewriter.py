# === BRIDGE FILE ===

from .v2.file_rewriter import rewrite_file
from .v2.line_rewriter import rewrite_line
from .v2.project_rewriter import rewrite_project
from .v2.debug import preview_changes

__all__ = [
    "rewrite_file",
    "rewrite_line",
    "rewrite_project",
    "preview_changes",
]