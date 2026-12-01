import os

# BASE DIR (auto detect — no hardcoding issue)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# -------- FILE PATHS --------
FILE_LIST_PATH = os.path.join(BASE_DIR, "file_paths", "files_for_tracker.txt")

TRACK_FILE = os.path.join(BASE_DIR, "storage", "tracker_state.json")
SESSION_FILE = os.path.join(BASE_DIR, "storage", "sessions.json")

# -------- SETTINGS --------
REFRESH_INTERVAL = 2  # seconds


# -------- SAFETY: ensure folders exist --------
os.makedirs(os.path.join(BASE_DIR, "storage"), exist_ok=True)
os.makedirs(os.path.join(BASE_DIR, "file_paths"), exist_ok=True)