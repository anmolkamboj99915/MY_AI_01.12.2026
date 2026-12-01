import time
from threading import RLock


_lock = RLock()
_goal_intents = {}

def set_goal_intent(goal_id, priority=1, persistence=1.0):
    with _lock:
        if persistence < 0:
            persistence = 0.0
        if persistence > 1:
            persistence = 1.0

        if priority < 0:
            priority = 0

        _goal_intents[goal_id] = {
            "priority": priority,
            "persistence": persistence,
            "last_accessed": time.time(),
            "last_decay": time.time()
        }

def reinforce_goal(goal_id, boost=0.1):
    with _lock:
        data = _goal_intents.get(goal_id)
        if not isinstance(data, dict):
            return

        persistence = data.get("persistence", 1.0)
        priority = data.get("priority", 1)

        persistence += boost
        priority += boost * 0.5
        if priority > 10:
            priority = 10
        
        if priority < 0:
            priority = 0

        if persistence > 1.0:
            persistence = 1.0

        data["persistence"] = persistence
        data["priority"] = priority
        data["last_accessed"] = time.time()
        
def get_goal_intent(goal_id):
    with _lock:
        data = _goal_intents.get(goal_id)
        if not isinstance(data, dict):
            return {}

        data["last_accessed"] = time.time()
        return dict(data)
    
def get_all_goal_intents():
    with _lock:
        now = time.time()
        result = {}

        for gid, data in _goal_intents.items():
            if not isinstance(data, dict):
                continue
            data["last_accessed"] = now
            result[gid] = dict(data)

        return result
    
def get_top_goals(limit=5):
    
    with _lock:
        now = time.time()
        # safety cap
        MAX_GOALS = 1000
        if len(_goal_intents) > MAX_GOALS:
            sorted_items = sorted(
                _goal_intents.items(),
                key=lambda x: x[1].get("persistence", 0) if isinstance(x[1], dict) else 0
            )
            for gid, _ in sorted_items[:len(_goal_intents) - MAX_GOALS]:
                _goal_intents.pop(gid, None)
        
        valid = [
            (gid, data)
            for gid, data in _goal_intents.items()
            if isinstance(data, dict)
        ]
        sorted_goals = sorted(
            valid,
            key=lambda x: (
                x[1].get("priority", 0) * 0.6 +
                x[1].get("persistence", 0) * 0.3 +
                (1 / (now - x[1].get("last_accessed", now) + 1)) * 0.1
            ),
            reverse=True
        )

        # update access for selected goals
        for gid, data in sorted_goals[:limit]:
            if isinstance(data, dict):
                data["last_accessed"] = now
                
        return [(gid, dict(data)) for gid, data in sorted_goals[:limit]]

def decay_intents():
    with _lock:
        _decay_internal()
        
def _decay_internal():
    now = time.time()

    for gid, data in list(_goal_intents.items()):
        if not isinstance(data, dict):
            _goal_intents.pop(gid, None)
            continue

        last_decay = data.get("last_decay", now)
        persistence = data.get("persistence", 1.0)

        age = now - last_decay
        decay_factor = 0.99 ** (max(age, 1) / 10)
        persistence *= decay_factor

        if persistence < 0:
            persistence = 0.0

        data["persistence"] = persistence
        data["last_decay"] = now

        if persistence < 0.1:
            _goal_intents.pop(gid, None)
                    
def get_top_goals_with_decay(limit=5):
    with _lock:
        now = time.time()
        _decay_internal()

        # safety cap
        MAX_GOALS = 1000
        if len(_goal_intents) > MAX_GOALS:
            sorted_items = sorted(
                _goal_intents.items(),
                key=lambda x: x[1].get("persistence", 0) if isinstance(x[1], dict) else 0
            )
            for gid, _ in sorted_items[:len(_goal_intents) - MAX_GOALS]:
                _goal_intents.pop(gid, None)
                
        valid = [
            (gid, data)
            for gid, data in _goal_intents.items()
            if isinstance(data, dict)
        ]

        sorted_goals = sorted(
            valid,
            key=lambda x: (
                x[1].get("priority", 0) * 0.6 +
                x[1].get("persistence", 0) * 0.3 +
                (1 / (now - x[1].get("last_accessed", now) + 1)) * 0.1           
            ),
            reverse=True
        )

        # update access for selected goals
        for gid, data in sorted_goals[:limit]:
            if isinstance(data, dict):
                data["last_accessed"] = now

        return [(gid, dict(data)) for gid, data in sorted_goals[:limit]]