import logging
import os
import traceback

# ================= BASE PATH =================
BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.dirname(
            os.path.dirname(os.path.abspath(__file__))
        )
    )
)

LOG_DIR = os.path.join(BASE_DIR, "logs")
os.makedirs(LOG_DIR, exist_ok=True)

LOG_FILE = os.path.join(LOG_DIR, "system.log")

# ================= LOG LEVEL =================
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()

if not hasattr(logging, LOG_LEVEL):
    LOG_LEVEL = "INFO"

# ================= FORMATTER =================
class RequestFormatter(logging.Formatter):
    def format(self, record):
        if not hasattr(record, "request_id"):
            record.request_id = "SYSTEM"

        if not hasattr(record, "job_id"):
            record.job_id = "NO_JOB"

        return super().format(record)


# ================= LOGGER =================
logger = logging.getLogger("my_ai")
logger.setLevel(getattr(logging, LOG_LEVEL))

# Prevent duplicate handlers (stronger check)
if logger.hasHandlers():
    logger.handlers.clear()

formatter = RequestFormatter(
    "%(asctime)s | %(levelname)s | %(name)s | [REQ:%(request_id)s] | [JOB:%(job_id)s] | %(message)s"
)

# File handler
try:
    file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8", delay=True)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
except Exception as e:
    print(f"[Logger ERROR] File handler failed → {e}")

# Console handler
try:
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
except Exception as e:
    print(f"[Logger ERROR] Console handler failed → {e}")


# ================= HELPER FUNCTIONS =================

def log_info(message, request_id="SYSTEM", job_id="NO_JOB"):
    logger.info(message, extra={"request_id": request_id, "job_id": job_id})


def log_warning(message, request_id="SYSTEM", job_id="NO_JOB"):
    logger.warning(message, extra={"request_id": request_id, "job_id": job_id})


def log_error(message, request_id="SYSTEM", job_id="NO_JOB", exc=None):
    if exc:
        trace = "".join(traceback.format_exception(type(exc), exc, exc.__traceback__))
        message = f"{message} | ERROR: {str(exc)} | TRACE: {trace}"
    logger.error(message, extra={"request_id": request_id, "job_id": job_id})


def log_debug(message, request_id="SYSTEM", job_id="NO_JOB"):
    logger.debug(message, extra={"request_id": request_id, "job_id": job_id})