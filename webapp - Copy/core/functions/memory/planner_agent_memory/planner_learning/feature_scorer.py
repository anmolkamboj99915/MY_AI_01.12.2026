from collections import defaultdict

_feature_scores = defaultdict(lambda: {
    "success": 0,
    "failure": 0
})


def update_feature_score(features, success=True):
    if not isinstance(features, list):
        return

    for f in features:
        if not isinstance(f, str):
            continue
        key = f.strip().lower()
        if not key:
            continue

        if success:
            _feature_scores[key]["success"] += 1
        else:
            _feature_scores[key]["failure"] += 1


def get_feature_importance(features):
    if not isinstance(features, list):
        return {}
    result = {}

    for f in features:
        if not isinstance(f, str):
            continue

        key = f.strip().lower()
        if not key:
            continue

        data = _feature_scores.get(key, {})

        success = data.get("success", 0)
        failure = data.get("failure", 0)

        score = success - failure

        result[f] = score

    return result