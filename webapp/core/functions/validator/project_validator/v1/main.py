import os

from core.functions.logging.logger.logger import logger

from .syntax_checker import check_python_syntax
from .django_checker import check_django_structure
from .runtime_checker import run_django_check


class ProjectValidator:

    def validate(self, project_path):

        if not project_path or not isinstance(project_path, str) or not os.path.exists(project_path):
            logger.error("Invalid project_path")
            return {
                "valid": False,
                "errors": ["Invalid project path"],
                "files_checked": 0
            }

        logger.info(f"Validation started → {str(project_path)}")

        errors = []
        files_checked = 0

        result = check_python_syntax(project_path)

        if not isinstance(result, tuple) or len(result) != 3:
            logger.error("Syntax checker returned invalid response")
            return {
                "valid": False,
                "errors": ["Syntax checker failure"],
                "files_checked": 0
            }

        all_files, syntax_errors, checked = result

        if not isinstance(all_files, (list, tuple, set)):
            all_files = []

        errors.extend(syntax_errors)
        files_checked += checked

        is_django, django_errors = check_django_structure(all_files)

        errors.extend(django_errors)

        if is_django:
            runtime_errors = run_django_check(project_path)
            if isinstance(runtime_errors, list):
                errors.extend(runtime_errors)

        valid = len(errors) == 0

        logger.info(f"Validation complete → valid={valid}, errors={len(errors)}")

        return {
            "valid": valid,
            "errors": errors,
            "files_checked": files_checked
        }