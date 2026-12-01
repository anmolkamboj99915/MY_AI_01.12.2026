import os
from config import FILE_LIST_PATH


def load_file_list():
    """
    Reads file paths from files_for_tracker.txt
    Returns only valid existing file paths
    """

    if not os.path.exists(FILE_LIST_PATH):
        return []

    valid_paths = []

    with open(FILE_LIST_PATH, "r", encoding="utf-8") as f:
        for line in f:
            path = line.strip()

            if not path:
                continue

            # normalize path
            path = os.path.normpath(path)

            # only keep valid files
            if os.path.exists(path) and os.path.isfile(path):
                valid_paths.append(path)

    return valid_paths