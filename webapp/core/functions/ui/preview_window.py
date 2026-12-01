import os

from core.functions.preview.preview_engine import start_preview
from core.functions.logging.logger.logger import log_error


def launch_preview(project_path, components, context):
    if not project_path or not isinstance(project_path, str) or not os.path.exists(project_path):
        log_error("[PREVIEW] Invalid project path")
        return

    try:
        start_preview(project_path, components, context)
    except Exception as e:
        log_error(f"[PREVIEW WINDOW ERROR] {e}")