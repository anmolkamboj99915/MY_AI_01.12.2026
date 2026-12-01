from core.functions.logging.logger import log_error, log_info
import os
import time


def resolve_path(project_path, file_path):
    if not isinstance(file_path, str) or not file_path.strip():
        return None

    if not isinstance(project_path, str) or not project_path.strip():
        return None

    if os.path.isabs(file_path):
        full_path = os.path.normpath(file_path)
    else:
        full_path = os.path.normpath(os.path.join(project_path, file_path))

    # 🔧 FIX 2: use realpath to prevent symlink escape
    abs_root = os.path.realpath(project_path)
    abs_path = os.path.realpath(full_path)

    abs_root_norm = os.path.normcase(abs_root)
    abs_path_norm = os.path.normcase(abs_path)

    try:
        if os.path.commonpath([abs_root_norm, abs_path_norm]) != abs_root_norm:
            return None
    except ValueError:
        return None

    # 🔧 FIX 1: return absolute safe path
    return abs_path


def read_file(full_path, file_path, request_id=None):
    if not isinstance(full_path, str) or not full_path.strip():
        log_error(f"Invalid path [{file_path}]", request_id=request_id)
        return None

    if not os.path.exists(full_path):
        log_error(f"File not found [{file_path}]", request_id=request_id)
        return None

    if os.path.isdir(full_path):
        log_error(f"Path is a directory [{file_path}]", request_id=request_id)
        return None

    if os.path.getsize(full_path) > 2_000_000:
        log_error(f"File too large [{file_path}]", request_id=request_id)
        return None

    try:
        with open(full_path, "r", encoding="utf-8", errors="replace") as f:
            return f.read(1000000)
    except Exception as e:
        log_error(
            f"Debugger failed to read file [{file_path}] → {e}",
            request_id=request_id
        )
        return None


def write_file(full_path, content, file_path, request_id=None):
    if not isinstance(full_path, str) or not full_path.strip():
        log_error(f"Invalid path [{file_path}]", request_id=request_id)
        return False

    if os.path.isdir(full_path):
        log_error(f"Path is a directory [{file_path}]", request_id=request_id)
        return False

    for attempt in range(2):
        temp_path = None
        try:
            log_info(f"Write attempt {attempt+1} → {file_path}", request_id=request_id)

            # 🔧 FIX 3: avoid mutating input
            safe_content = content
            if safe_content is None:
                safe_content = ""
            elif not isinstance(safe_content, str):
                safe_content = str(safe_content)

            safe_content = safe_content[:1000000]

            dir_name = os.path.dirname(full_path)
            if dir_name:
                os.makedirs(dir_name, exist_ok=True)

            temp_path = f"{full_path}.{int(time.time() * 1000)}.{os.getpid()}.tmp"

            with open(temp_path, "w", encoding="utf-8") as f:
                f.write(safe_content)

            os.replace(temp_path, full_path)

            log_info(f"File written successfully [{file_path}]", request_id=request_id)
            return True

        except Exception as e:
            if attempt == 1:
                log_error(
                    f"Debugger write failed [{file_path}] → {e}",
                    request_id=request_id
                )
                return False
            time.sleep(0.5)

        finally:
            try:
                if temp_path and os.path.exists(temp_path):
                    os.remove(temp_path)
            except Exception:
                pass