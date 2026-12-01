import logging
import sys
from config.settings import Settings

# Prevent duplicate handlers if re-imported
_logger_initialized = False


def _setup_logger():
    global _logger_initialized

    if _logger_initialized:
        return

    logger = logging.getLogger()

    # ✅ ALWAYS set level (even if handlers exist)
    logger.setLevel(logging.DEBUG if Settings.DEBUG else logging.INFO)

    # If handlers already exist, don't add new ones
    if logger.handlers:
        _logger_initialized = True
        return

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%H:%M:%S"
    )

    # Console handler (stdout)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)

    # ✅ Ensure handler respects DEBUG
    console_handler.setLevel(logging.DEBUG if Settings.DEBUG else logging.INFO)

    logger.addHandler(console_handler)

    _logger_initialized = True


def log_info(message: str):
    _setup_logger()
    logging.info(message)


def log_error(message: str):
    _setup_logger()
    logging.error(message)


def log_warning(message: str):
    _setup_logger()
    logging.warning(message)


def log_debug(message: str):
    _setup_logger()
    logging.debug(message)