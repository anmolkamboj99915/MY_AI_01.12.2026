import threading

_beliefs = {}
_belief_lock = threading.Lock()
MAX_BELIEFS = 5000

def reinforce_belief(key, confidence):
    if not isinstance(key, str):
        return

    key = key.strip().lower()

    try:
        confidence = float(confidence)
    except Exception:
        return

    with _belief_lock:
        # -------- SIZE CONTROL (CRITICAL FIX) --------
        if key not in _beliefs and len(_beliefs) >= MAX_BELIEFS:
            if _beliefs:  # ← ADD THIS SAFETY CHECK
                try:
                    lowest_key = min(_beliefs, key=lambda k: _beliefs[k])
                    _beliefs.pop(lowest_key)
                except Exception:
                    pass

        if key not in _beliefs:
            _beliefs[key] = 0

        _beliefs[key] += confidence

        # clamp
        _beliefs[key] = max(min(_beliefs[key], 10), -10)


def get_belief_score(key):
    if not isinstance(key, str):
        return 0

    key = key.strip().lower()

    with _belief_lock:
        return _beliefs.get(key, -0.5)
    