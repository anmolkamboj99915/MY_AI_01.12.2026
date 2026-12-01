import os
import py_compile
from core.functions.logging.logger.logger import logger


def check_python_syntax(project_path):

    if not project_path or not isinstance(project_path, str) or not os.path.exists(project_path):
        logger.error("Invalid project_path")
        return [], ["Invalid project path"], 0

    errors = []
    files_checked = 0
    all_files = []

    for root, _, files in os.walk(project_path):
        for file in files:

            full_path = os.path.join(root, file)
            relative_path = os.path.relpath(full_path, project_path).replace("\\", "/")

            all_files.append(relative_path)

            if file.endswith(".py"):
                try:
                    py_compile.compile(full_path, doraise=True)
                    files_checked += 1
                except Exception as e:
                    error_msg = f"Syntax error in {relative_path} → {str(e)[:500]}"
                    logger.error(error_msg)
                    errors.append(error_msg)

    return all_files, errors, files_checked