import json
import os
import tempfile

BASE_DIR = os.path.dirname(__file__)
REGISTRY_PATH = os.path.join(BASE_DIR, "projects_index.json")

MAX_ENTRIES = 200


def _ensure_file():
    try:
        os.makedirs(os.path.dirname(REGISTRY_PATH), exist_ok=True)

        if not os.path.exists(REGISTRY_PATH):
            with open(REGISTRY_PATH, "w", encoding="utf-8") as f:
                json.dump([], f)
        else:
            # repair corrupted file
            try:
                with open(REGISTRY_PATH, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if not isinstance(data, list):
                        raise ValueError
            except Exception:
                with open(REGISTRY_PATH, "w", encoding="utf-8") as f:
                    json.dump([], f)

    except Exception as e:
        print(f"[registry ensure error] {e}")


def load_registry():
    _ensure_file()

    try:
        with open(REGISTRY_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)

        if not isinstance(data, list):
            return []

        return data

    except Exception as e:
        print(f"[registry load error] {e}")
        return []


def _is_valid_entry(entry):
    if not isinstance(entry, dict):
        return False

    name = entry.get("project_name")

    if not isinstance(name, str) or not name.strip():
        return False

    features = entry.get("features")

    if not isinstance(features, list):
        return False

    if not all(isinstance(f, str) and f.strip() for f in features):
        return False

    return True


def _safe_write(path, data):
    temp_name = None
    try:
        dir_name = os.path.dirname(path)
        os.makedirs(dir_name, exist_ok=True)

        with tempfile.NamedTemporaryFile("w", delete=False, dir=dir_name, encoding="utf-8") as tmp:
            json.dump(data, tmp, indent=2)
            temp_name = tmp.name

        os.replace(temp_name, path)

    except Exception as e:
        print(f"[registry write error] {e}")

        # cleanup temp file if it exists
        if temp_name and os.path.exists(temp_name):
            try:
                os.remove(temp_name)
            except Exception:
                pass


def save_project(entry):
    if not _is_valid_entry(entry):
        return

    data = load_registry()

    name = entry.get("project_name").strip().lower()

    # deduplicate (normalize both sides)
    data = [
        p for p in data
        if not isinstance(p.get("project_name"), str) or p.get("project_name").strip().lower() != name
    ]

    entry = dict(entry)
    entry["project_name"] = name   # ← normalize stored value
    entry["features"] = sorted({
        f.strip().lower()
        for f in entry.get("features", [])
        if isinstance(f, str) and f.strip()
    })

    data.append(entry)

    if len(data) > MAX_ENTRIES:
        data = data[-MAX_ENTRIES:]

    _safe_write(REGISTRY_PATH, data)