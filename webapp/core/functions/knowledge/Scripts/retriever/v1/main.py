from core.functions.logging.logger import logger

from .embedding import generate_embedding
from .query_handler import query_collection
from .postprocess import process_results


def retrieve(query, n_results=5, tech=None, request_id=None):

    # ---------------- VALIDATION ----------------
    if not isinstance(query, str) or not query.strip():
        logger.warning(
            "Empty or invalid query received for retrieval",
            extra={"request_id": request_id} if request_id else {}
        )
        return ""

    if not isinstance(n_results, int) or n_results <= 0:
        n_results = 5

    if isinstance(tech, str):
        tech = tech.lower()
    else:
        tech = None

    # ---------------- EMBEDDING ----------------
    embedding = generate_embedding(query, request_id)

    if embedding is None:
        logger.warning(
            "Embedding generation returned None",
            extra={"request_id": request_id} if request_id else {}
        )
        return ""

    # ---------------- QUERY ----------------
    results = query_collection(embedding, n_results, tech, request_id)

    if not isinstance(results, dict):
        logger.warning(
            "Invalid results returned from vector DB",
            extra={"request_id": request_id} if request_id else {}
        )
        return ""

    # ---------------- POSTPROCESS ----------------
    try:
        return process_results(results, query, tech, request_id)
    except Exception as e:
        logger.error(
            f"Post-processing failed → {e}",
            extra={"request_id": request_id} if request_id else {}
        )
        return ""