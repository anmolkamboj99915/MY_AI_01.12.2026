from core.functions.logging.logger.logger import logger


def check_django_structure(all_files):

    errors = []

    if not all_files or not isinstance(all_files, (list, tuple, set)):
        logger.error("Invalid all_files input")
        return False, ["Invalid file list"]

    is_django = any(f.endswith("settings.py") for f in all_files)

    if not is_django:
        logger.info("No Django project detected → skipping Django validation")
        return False, errors

    logger.info("Django project detected → validating structure")

    required_files = ["manage.py"]

    has_settings = any(f.endswith("settings.py") for f in all_files)
    has_urls = any(f.endswith("urls.py") for f in all_files)
    has_wsgi = any(f.endswith("wsgi.py") for f in all_files)

    for rf in required_files:
        if not any(f.endswith(rf) for f in all_files):
            error_msg = f"Missing required file → {rf}"
            logger.error(error_msg)
            errors.append(error_msg)

    if not has_settings:
        logger.error("Missing settings.py")
        errors.append("Missing settings.py")

    if not has_urls:
        logger.error("Missing urls.py")
        errors.append("Missing urls.py")

    if not has_wsgi:
        logger.error("Missing wsgi.py")
        errors.append("Missing wsgi.py")

    return True, errors