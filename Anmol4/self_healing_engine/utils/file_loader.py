import os

from core.logger import log_error


def load_file(path: str) -> str:
    if not path or not os.path.exists(path):
        log_error(f"[FILE] File not found: {path}")
        return ""

    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            return f.read()

    except Exception as e:
        log_error(f"[FILE] Read failed: {e}")
        return ""


def save_file(path: str, content: str) -> bool:
    if not path:
        log_error("[FILE] Invalid path")
        return False

    try:
        directory = os.path.dirname(path)

        if directory and not os.path.exists(directory):
            os.makedirs(directory, exist_ok=True)

        with open(path, "w", encoding="utf-8") as f:
            f.write(content)

        return True

    except Exception as e:
        log_error(f"[FILE] Write failed: {e}")
        return False


def file_exists(path: str) -> bool:
    return os.path.exists(path)


def list_python_files(directory: str) -> list:
    files = []

    if not directory or not os.path.exists(directory):
        return files

    try:
        for root, _, filenames in os.walk(directory):
            for name in filenames:
                if name.endswith(".py"):
                    files.append(os.path.abspath(os.path.join(root, name)))
    except Exception as e:
        log_error(f"[FILE] Listing failed: {e}")

    return files


def load_paths_file(path: str) -> list:
    """
    Load file paths from a text file
    Ignores empty lines and comments (#)
    """

    paths = []
    seen = set()

    if not path or not os.path.exists(path):
        log_error(f"[PATH] Path file not found: {path}")
        return paths

    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            for line in f:
                line = line.strip()

                # remove quotes
                if (line.startswith('"') and line.endswith('"')) or (line.startswith("'") and line.endswith("'")):
                    line = line[1:-1].strip()

                # full line comment
                if line.startswith("#"):
                    continue

                # strip inline comments only if not inside quotes
                if " #" in line:
                    in_quote = False
                    new_line = []

                    for ch in line:
                        if ch in ("'", '"'):
                            in_quote = not in_quote
                        if ch == " #" and not in_quote:
                            break
                        new_line.append(ch)

                    line = "".join(new_line).strip()

                if not line:
                    continue

                # URLs
                if line.startswith(("http://", "https://")):
                    if line not in seen:
                        paths.append(line)
                        seen.add(line)
                    continue

                if os.path.exists(line):
                    if os.path.isfile(line) and line.lower().endswith(".py"):
                        normalized = os.path.abspath(line)
                        if normalized not in seen:
                            paths.append(normalized)
                            seen.add(normalized)

                    elif os.path.isdir(line):
                        for file_path in list_python_files(line):
                            normalized = os.path.abspath(file_path)
                            if normalized not in seen:
                                paths.append(normalized)
                                seen.add(normalized)
                else:
                    log_error(f"[PATH] Invalid path: {line}")

    except Exception as e:
        log_error(f"[PATH] Failed to read path file: {e}")

    return paths