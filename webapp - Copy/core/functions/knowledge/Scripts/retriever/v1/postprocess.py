from core.functions.logging.logger import logger


def process_results(results, query, tech, request_id=None):

    # ---------------- SAFE EXTRACTION ----------------
    documents = results.get("documents") if isinstance(results, dict) else None
    metadatas = results.get("metadatas") if isinstance(results, dict) else None

    if (
        not isinstance(documents, list)
        or not documents
        or not isinstance(documents[0], list)
        or not documents[0]
    ):
        logger.info(
            f"No relevant knowledge found for query: {query}",
            extra={"request_id": request_id} if request_id else {}
        )
        return ""

    docs_list = documents[0]

    # ---------------- SAFE METADATA ----------------
    if isinstance(metadatas, list) and metadatas and isinstance(metadatas[0], list):
        meta_list = metadatas[0]
    else:
        meta_list = []

    # ensure same length
    if len(meta_list) < len(docs_list):
        meta_list.extend([{}] * (len(docs_list) - len(meta_list)))
    elif len(meta_list) > len(docs_list):
        meta_list = meta_list[:len(docs_list)]

    seen = set()
    unique_docs = []
    external_count = 0

    # ---------------- PROCESS ----------------
    for doc, meta in zip(docs_list, meta_list):

        if not doc:
            continue

        if not isinstance(doc, str):
            doc = str(doc)

        if doc in seen:
            continue

        # control external data noise
        if isinstance(meta, dict) and meta.get("source_type") == "external_projects":
            if external_count >= 2:
                continue
            external_count += 1

        seen.add(doc)
        unique_docs.append(doc)

    logger.info(
        f"Retrieved {len(unique_docs)} knowledge chunks"
        + (f" (filtered by tech: {tech})" if tech else ""),
        extra={"request_id": request_id} if request_id else {}
    )

    result_text = "\n".join(unique_docs)

    # ---------------- SAFE TRIM ----------------
    if len(result_text) > 4000:
        result_text = result_text[:4000].rsplit(" ", 1)[0]

    return result_text