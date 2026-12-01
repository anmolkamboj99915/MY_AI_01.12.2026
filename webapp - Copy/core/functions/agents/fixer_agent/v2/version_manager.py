import threading


class VersionManager:
    """
    Handles safe snapshot + rollback of file states.

    Purpose:
    - prevent destructive fixes
    - allow safe experimentation
    - restore last known good state on failure
    """

    MAX_VERSIONS_PER_FILE = 5

    def __init__(self):
        self._lock = threading.Lock()
        self._snapshots = {}  # {file_path: [versions]}

    def save_snapshot(self, file_path, code):
        """
        Save current version before applying changes

        :param file_path: str
        :param code: str
        """

        if not file_path:
            return

        try:
            if not isinstance(code, str):
                code = str(code or "")

            with self._lock:
                if file_path not in self._snapshots:
                    self._snapshots[file_path] = []

                self._snapshots[file_path].append(code)

                # limit memory
                if len(self._snapshots[file_path]) > self.MAX_VERSIONS_PER_FILE:
                    self._snapshots[file_path] = self._snapshots[file_path][-self.MAX_VERSIONS_PER_FILE:]

        except Exception:
            pass

    def rollback(self, file_path):
        """
        Get last safe version

        :param file_path: str
        :return: code or None
        """

        if not file_path:
            return None

        try:
            with self._lock:
                versions = self._snapshots.get(file_path)

                if not versions:
                    return None

                # return last snapshot
                return versions[-1]

        except Exception:
            return None

    def has_snapshot(self, file_path):
        """
        Check if snapshot exists
        """
        try:
            with self._lock:
                return bool(self._snapshots.get(file_path))
        except Exception:
            return False

    def clear(self, file_path=None):
        """
        Clear snapshots (optional)
        """
        try:
            with self._lock:
                if file_path:
                    self._snapshots.pop(file_path, None)
                else:
                    self._snapshots.clear()
        except Exception:
            pass