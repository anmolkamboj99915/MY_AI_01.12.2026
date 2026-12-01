from core.functions.logging.logger import log_error


def build_context(base_context, feature_scores):
    try:
        if not isinstance(base_context, dict):
            return base_context
        
        if not isinstance(feature_scores, dict):
            feature_scores = {}

        features = base_context.get("features", [])

        if not isinstance(features, list):
            features = []

        features = list({
            str(f): f for f in features if isinstance(f, (str, int, float))
        }.values())

        sorted_features = sorted(
            features,
            key=lambda f: feature_scores.get(str(f), 0),
            reverse=True
        )

        new_context = dict(base_context)
        new_context["prioritized_features"] = sorted_features[:10]

        return new_context

    except Exception as e:
        log_error(f"[CONTEXT_BUILDER] Failed → {e}")
        return base_context
    