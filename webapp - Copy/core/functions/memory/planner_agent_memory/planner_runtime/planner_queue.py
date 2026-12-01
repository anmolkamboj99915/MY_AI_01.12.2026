import json
import os
import time
import threading
import tempfile
import hashlib


# ✅ SAFE IMPORTS (CRITICAL FIX)
try:
    from core.functions.memory.planner_agent_memory.planner_learning.feature_scorer import get_feature_importance
except Exception:
    def get_feature_importance(features):
        return {}

try:
    from core.functions.memory.planner_agent_memory.planner_memory.knowledge_graph import add_relation
except Exception:
    def add_relation(a, b):
        pass


BASE_DIR = os.path.dirname(__file__)
QUEUE_PATH = os.path.join(BASE_DIR, "planner_queue.json")

MAX_QUEUE = 500
PROCESS_COOLDOWN = 300  # seconds

_lock = threading.Lock()


def _ensure():
    try:
        os.makedirs(os.path.dirname(QUEUE_PATH), exist_ok=True)

        if not os.path.exists(QUEUE_PATH):
            with open(QUEUE_PATH, "w", encoding="utf-8") as f:
                json.dump([], f)
        else:
            try:
                with open(QUEUE_PATH, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if not isinstance(data, list):
                        raise ValueError
            except Exception:
                with open(QUEUE_PATH, "w", encoding="utf-8") as f:
                    json.dump([], f)

    except Exception as e:
        print(f"[QUEUE ERROR] Init/Repair failed → {e}")


def _load():
    _ensure()
    try:
        with open(QUEUE_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except Exception as e:
        print(f"[QUEUE ERROR] Load failed → {e}")
        return []


def _safe_save(data):
    try:
        
        dir_name = os.path.dirname(QUEUE_PATH)
        os.makedirs(dir_name, exist_ok=True)

        if not isinstance(data, list):
            print("[QUEUE ERROR] Invalid data type for save")
            return False

        with tempfile.NamedTemporaryFile("w", delete=False, dir=dir_name, encoding="utf-8") as tmp:
            json.dump(data, tmp, indent=2)
            temp_name = tmp.name

        os.replace(temp_name, QUEUE_PATH)
        return True

    except Exception as e:
        print(f"[QUEUE ERROR] Safe save failed → {e}")

        try:
            with open(QUEUE_PATH, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
            return True
        except Exception as e2:
            print(f"[QUEUE ERROR] Fallback save failed → {e2}")
            return False


def _now():
    return int(time.time())


def _normalize_features(features):
    if not isinstance(features, list):
        return []

    clean = []
    for f in features:
        if not isinstance(f, str):
            continue
        f = f.strip().lower()
        if f:
            clean.append(f)

    seen = set()
    result = []
    for f in clean:
        if f not in seen:
            seen.add(f)
            result.append(f)
    return result


def _normalize_type(t):
    if not isinstance(t, str):
        return "project"
    return t.strip().lower()


def _get_identifier(item):
    if not isinstance(item, dict):
        return f"unknown_{id(item)}"

    val = (
        item.get("task_id")
        or item.get("goal_id")
        or item.get("project_name")
        or item.get("goal_title")
    )

    if isinstance(val, str) and val.strip():
        return val.strip()

    try:
        raw = json.dumps(item, sort_keys=True).encode("utf-8")
        return f"unknown_{hashlib.md5(raw).hexdigest()}"
    except Exception:
        return f"unknown_{id(item)}"


# ------------------ CORE ------------------

def add_to_queue(item):
    if not isinstance(item, dict):
        return

    identifier = _get_identifier(item)

    with _lock:
        success = False

        for _ in range(3):  # retry loop
            latest = _load()

            data_map = {
                _get_identifier(p): p
                for p in latest
                if isinstance(p, dict)
            }

            data_map.pop(identifier, None)

            features = _normalize_features(item.get("features", []))
            item_type = _normalize_type(item.get("type"))

            entry = {
                "id": identifier,
                "project_name": item.get("project_name") or identifier,
                "goal_title": item.get("goal_title"),
                "goal_id": item.get("goal_id"),
                "task_id": item.get("task_id"),
                "features": features,
                "type": item_type,
                "last_processed": 0,
                "priority": _calculate_priority(item_type, features)
            }

            data_map[identifier] = entry
            data = list(data_map.values())

            if len(data) > MAX_QUEUE:
                data = data[-MAX_QUEUE:]

            if _safe_save(data):
                latest_after_save = _load()

                found = any(
                    isinstance(p, dict) and p.get("id") == identifier
                    for p in latest_after_save
                )

                if found:
                    success = True
                    break
                else:
                    time.sleep(0.01)
            else:
                time.sleep(0.01)
            
        if not success:
            print(f"[QUEUE ERROR] Failed to enqueue item after retries → {identifier}")


def get():
    items = get_next_projects(limit=1)
    return items[0] if items else None


def get_next_projects(limit=5):
    if not isinstance(limit, int) or limit <= 0:
        limit = 5

    with _lock:
        data = _load()

        now = _now()
        eligible = []

        for item in data:
            if not isinstance(item, dict):
                continue

            last = item.get("last_processed", 0)
            if not isinstance(last, (int, float)):
                last = 0

            if now - last >= PROCESS_COOLDOWN:
                features = _normalize_features(item.get("features", []))
                item_type = _normalize_type(item.get("type"))

                priority = _calculate_priority(item_type, features)

                eligible.append({
                    **item,
                    "priority": priority
                })

        eligible.sort(key=lambda x: x.get("priority", 0), reverse=True)

        return eligible[:limit]


def mark_processed(identifier):
    if not isinstance(identifier, str):
        return

    identifier = identifier.strip()

    with _lock:
        data = _load()

        updated_ts = None

        for item in data:
            if not isinstance(item, dict):
                continue

            if item.get("id") == identifier or _get_identifier(item) == identifier:
                updated_ts = _now()
                item["last_processed"] = updated_ts

                features = item.get("features") or []

                for f in features:
                    try:
                        add_relation(identifier, f)
                    except Exception as e:
                        print(f"[QUEUE WARNING] KG update failed → {e}")

                break
            
        if updated_ts is None:
            return

        if _safe_save(data):
            latest_after_save = _load()

            verified = False

            for p in latest_after_save:
                if not isinstance(p, dict):
                    continue

                if p.get("id") == identifier:
                    if p.get("last_processed") == updated_ts:
                        verified = True
                    break

            if not verified:
                print(f"[QUEUE WARNING] Post-save verification failed → {identifier}")
        else:
            print(f"[QUEUE ERROR] Failed to persist processed state → {identifier}")


# ------------------ PRIORITY ENGINE ------------------

def _calculate_priority(item_type, features):
    score = 0

    if not isinstance(features, list):
        features = []

    score += len(features) * 2

    # ✅ SAFE FEATURE IMPORTANCE
    try:
        importance = get_feature_importance(features)
        if isinstance(importance, dict):
            score += sum(
                max(min(v, 10), -10)
                for v in importance.values()
                if isinstance(v, (int, float))
            )
    except Exception as e:
        print(f"[QUEUE WARNING] Feature importance failed → {e}")

    important = ["authentication", "database", "api", "testing"]

    for imp in important:
        if imp not in features:
            score += 3

    if item_type == "goal":
        score += 5
    elif item_type == "task":
        score += 3

    return score