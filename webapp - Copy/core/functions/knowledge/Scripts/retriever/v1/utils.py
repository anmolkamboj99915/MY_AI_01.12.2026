def normalize_scores(distances):
    """
    Convert distances to similarity scores (0 → 1 scale).
    Lower distance = higher similarity.
    """
    if (
        not isinstance(distances, list)
        or not distances
        or not isinstance(distances[0], list)
        or not distances[0]
    ):
        return []

    scores = []
    for d in distances[0]:
        try:
            if not isinstance(d, (int, float)):
                scores.append(0)
                continue

            score = 1 / (1 + d)
            scores.append(score)

        except Exception:
            scores.append(0)

    return scores


def split_sources(results):
    """
    Separate internal vs external documents using metadata.
    """
    if not isinstance(results, dict):
        return [], []

    documents = results.get("documents")
    metadatas = results.get("metadatas")

    if (
        not isinstance(documents, list)
        or not documents
        or not isinstance(documents[0], list)
    ):
        return [], []

    docs_list = documents[0]

    if isinstance(metadatas, list) and metadatas and isinstance(metadatas[0], list):
        meta_list = metadatas[0]
    else:
        meta_list = []

    # align lengths
    if len(meta_list) < len(docs_list):
        meta_list.extend([{}] * (len(docs_list) - len(meta_list)))
    elif len(meta_list) > len(docs_list):
        meta_list = meta_list[:len(docs_list)]

    internal = []
    external = []

    for doc, meta in zip(docs_list, meta_list):
        if not doc:
            continue

        if not isinstance(doc, str):
            doc = str(doc)

        if isinstance(meta, dict) and meta.get("source_type") == "external_projects":
            external.append(doc)
        else:
            internal.append(doc)

    return internal, external


def safe_get_results(results):
    """
    Prevent crashes due to malformed DB responses.
    """
    if not isinstance(results, dict):
        return {}

    documents = results.get("documents")

    if (
        not isinstance(documents, list)
        or not documents
        or not isinstance(documents[0], list)
    ):
        return {}

    return results