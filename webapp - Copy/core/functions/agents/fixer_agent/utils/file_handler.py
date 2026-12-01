import os
from core.functions.logging.logger import log_error, log_info


_MAX_FILE_SIZE = 2_000_000  # 2MB read cap
_MAX_WRITE_SIZE = 1_000_000  # 1MB write cap


def resolve_path(project_path, file_path):
    try:
        if not isinstance(project_path, str) or not isinstance(file_path, str):
            return os.path.normpath(
                file_path if isinstance(file_path, str) and os.path.isabs(file_path)
                else os.path.join(str(project_path or ""), str(file_path or ""))
            )

        if not project_path:
            return None

        base_path = os.path.abspath(project_path)

        full_path = (
            file_path if os.path.isabs(file_path)
            else os.path.join(base_path, file_path)
        )

        full_path = os.path.abspath(os.path.normpath(full_path))

        # 🔒 Windows drive safety
        if os.name == "nt":
            if os.path.splitdrive(base_path)[0].lower() != os.path.splitdrive(full_path)[0].lower():
                return None

        # 🔒 Path traversal protection
        try:
            if os.path.commonpath([base_path, full_path]) != base_path:
                return None
        except Exception:
            return None

        return full_path

    except Exception:
        return None


def read_file(full_path, file_path, request_id=None):
    if (
        not full_path
        or not isinstance(full_path, str)
        or not os.path.exists(full_path)
        or not os.path.isfile(full_path)
    ):
        log_error(f"File not found [{file_path}]", request_id=request_id)
        return None

    try:
        try:
            size = os.path.getsize(full_path)
            if size > _MAX_FILE_SIZE:
                log_error(f"File too large [{file_path}]", request_id=request_id)
                return None
        except Exception:
            pass

        with open(full_path, "r", encoding="utf-8", errors="replace") as f:
            content = f.read(_MAX_FILE_SIZE)

        # 🔒 ensure string return always
        if not isinstance(content, str):
            content = str(content or "")

        return content

    except Exception as e:
        log_error(
            f"Failed to read file [{file_path}] → {str(e)[:300]}",
            request_id=request_id
        )
        return None


def write_file(full_path, content, file_path, request_id=None):
    try:
        if not full_path or not isinstance(full_path, str):
            log_error(f"Invalid path [{file_path}]", request_id=request_id)
            return False

        # 🔒 enforce absolute path
        if not os.path.isabs(full_path):
            log_error(f"Unsafe path [{file_path}]", request_id=request_id)
            return False

        # 🔒 normalize content
        if not isinstance(content, str):
            content = str(content or "")

        # 🔒 enforce write size limit
        content = content[:_MAX_WRITE_SIZE]

        dir_name = os.path.dirname(full_path)

        if dir_name:
            try:
                os.makedirs(dir_name, exist_ok=True)
            except Exception as e:
                log_error(
                    f"Failed to create directory [{file_path}] → {str(e)[:200]}",
                    request_id=request_id
                )
                return False

        # 🔒 prevent writing over non-file
        if os.path.exists(full_path) and not os.path.isfile(full_path):
            log_error(f"Invalid file target [{file_path}]", request_id=request_id)
            return False

        tmp_path = full_path + ".tmp"

        try:
            with open(tmp_path, "w", encoding="utf-8") as f:
                f.write(content)

            # 🔒 atomic replace
            os.replace(tmp_path, full_path)

        except Exception:
            try:
                if os.path.exists(tmp_path):
                    os.remove(tmp_path)
            except Exception:
                pass
            raise

        log_info(f"File written [{file_path}]", request_id=request_id)

        return True

    except Exception as e:
        log_error(
            f"Failed to write fixed file [{file_path}] → {str(e)[:300]}",
            request_id=request_id
        )
        return False


# ✅ NEW: pipeline-compatible wrappers (CRITICAL for integration)

def make_file_loader(project_path):
    """
    Returns callable(file_path) → code
    Compatible with PipelineOrchestrator
    """
    def loader(file_path):
        full_path = resolve_path(project_path, file_path)
        return read_file(full_path, file_path)
    return loader


def make_file_writer(project_path, request_id=None):
    """
    Returns callable(file_path, content)
    Compatible with PipelineOrchestrator
    """
    def writer(file_path, content):
        full_path = resolve_path(project_path, file_path)
        return write_file(full_path, content, file_path, request_id=request_id)
    return writer