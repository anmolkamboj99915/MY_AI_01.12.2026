import json
import os
from datetime import datetime
from collections import defaultdict
from copy import deepcopy
from config import SESSION_FILE


def load_sessions():
    if os.path.exists(SESSION_FILE):
        try:
            with open(SESSION_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {"sessions": []}
    return {"sessions": []}


def save_sessions(data):
    with open(SESSION_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def create_new_session():
    data = load_sessions()

    existing_ids = [
        int(s["id"].split("_")[1])
        for s in data["sessions"]
        if s["id"].startswith("session_") and s["id"].split("_")[1].isdigit()
    ]

    next_id = max(existing_ids, default=0) + 1
    session_id = f"session_{next_id}"

    session = {
        "id": session_id,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "files": {},
        "history": [],
        "commits": []
    }

    data["sessions"].append(session)
    save_sessions(data)

    return session


# ✅ CRITICAL: normalization restored
def _normalize_state(file_state):
    normalized = {}

    for path, value in file_state.items():
        if isinstance(value, dict):
            normalized[path] = {
                "changed": value.get("changed", False),
                "deleted": value.get("deleted", False),
                "renamed": value.get("renamed", False)
            }
        else:
            normalized[path] = {
                "changed": bool(value),
                "deleted": False,
                "renamed": False
            }

    return normalized


def update_session(session_id, file_state):
    data = load_sessions()
    updated = False

    normalized = _normalize_state(file_state)

    for session in data["sessions"]:
        if session["id"] == session_id:
            session["files"] = normalized

            if "history" not in session:
                session["history"] = []

            # ✅ correct changed detection
            changed_files = [
                p for p, v in normalized.items() if v.get("changed")
            ]

            session["history"].append({
                "time": datetime.now().isoformat(),
                "changed_count": len(changed_files),
                "changed_files": changed_files
            })

            updated = True
            break

    if updated:
        save_sessions(data)


def get_session(session_id):
    data = load_sessions()
    for session in data["sessions"]:
        if session["id"] == session_id:
            return session
    return None


# ✅ FIXED DIFF ENGINE (FULL FEATURE)
def compute_session_diff(old_session, new_session):
    old_files = _normalize_state(old_session.get("files", {}))
    new_files = _normalize_state(new_session.get("files", {}))

    added, removed, changed, deleted, renamed = [], [], [], [], []

    for path, new_val in new_files.items():
        if path not in old_files:
            added.append(path)
        else:
            old_val = old_files[path]

            if new_val["deleted"] and not old_val["deleted"]:
                deleted.append(path)
            elif new_val["renamed"] and not old_val["renamed"]:
                renamed.append(path)
            elif new_val["changed"] and not old_val["changed"]:
                changed.append(path)

    for path in old_files:
        if path not in new_files:
            removed.append(path)

    return {
        "added": added,
        "removed": removed,
        "changed": changed,
        "deleted": deleted,
        "renamed": renamed
    }


def generate_summary(diff):
    return (
        f"{len(diff['added'])} added, "
        f"{len(diff['removed'])} removed, "
        f"{len(diff['changed'])} modified, "
        f"{len(diff['deleted'])} deleted, "
        f"{len(diff['renamed'])} renamed"
    )


# ---------------- ANALYTICS ----------------
def build_file_timeline(session):
    timeline = defaultdict(list)

    for entry in session.get("history", []):
        time = entry["time"]
        for f in entry.get("changed_files", []):
            timeline[f].append(time)

    return dict(timeline)


def get_most_edited_files(session, top_n=5):
    timeline = build_file_timeline(session)
    counts = [(f, len(times)) for f, times in timeline.items()]
    counts.sort(key=lambda x: x[1], reverse=True)
    return counts[:top_n]


def cluster_by_folder(files):
    clusters = defaultdict(list)
    for f in files:
        folder = os.path.dirname(f)
        clusters[folder].append(f)
    return dict(clusters)


# ---------------- COMMIT SYSTEM ----------------
def create_commit(session_id, message):
    data = load_sessions()

    for session in data["sessions"]:
        if session["id"] == session_id:

            if "commits" not in session:
                session["commits"] = []

            commit = {
                "time": datetime.now().isoformat(),
                "message": message,
                "files": deepcopy(session["files"])  # ✅ FIX deep copy
            }

            session["commits"].append(commit)
            break

    save_sessions(data)


def get_commits(session_id):
    session = get_session(session_id)
    if not session:
        return []
    return session.get("commits", [])