_values = {
    "efficiency": 1.0,
    "scalability": 1.0,
    "reliability": 1.0,
    "learning": 1.2,
    "exploration": 0.8
}

def evaluate_goal(goal_title: str):
    score = 0

    # -------- FIX 1 --------
    if not isinstance(goal_title, str):
        return 0

    title = goal_title.strip().lower()

    if "optimize" in title or "improve" in title:
        score += _values["efficiency"]

    if "scale" in title:
        score += _values["scalability"]

    if "robust" in title or "reliable" in title:
        score += _values["reliability"]

    if "learn" in title or "adapt" in title:
        score += _values["learning"]

    return score


def update_values(feedback: dict):
    if not isinstance(feedback, dict):
        return

    for k in _values:
        val = feedback.get(k)

        if val is True or val == 1:
            _values[k] += 0.05

            # -------- FIX 2 --------
            _values[k] = max(min(_values[k], 2.0), 0.5)