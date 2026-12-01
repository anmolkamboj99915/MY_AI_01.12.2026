import os
import threading
import chromadb
from core.functions.logging.logger import logger


_client = None
_collection = None
_lock = threading.Lock()


def get_collection():
    global _client, _collection

    if _collection is not None:
        return _collection

    try:
        with _lock:
            if _collection is None:
                db_path = "database/embedding_db"
                os.makedirs(db_path, exist_ok=True)

                _client = chromadb.PersistentClient(path=db_path)
                _collection = _client.get_or_create_collection("code_knowledge")

        return _collection

    except Exception as e:
        logger.error(f"[Chroma] Query init failed → {e}")
        return None


def query_collection(embedding, n_results, tech, request_id=None):

    # ---------------- VALIDATION ----------------
    if not embedding or not isinstance(embedding, (list, tuple)):
        return {}

    if not isinstance(n_results, int) or n_results <= 0:
        n_results = 5

    collection = get_collection()
    if collection is None:
        return {}

    try:
        query_args = {
            "query_embeddings": [embedding],
            "n_results": n_results
        }

        # simple filtering (safe)
        if tech and isinstance(tech, str):
            query_args["where"] = {"topic": tech.lower()}

        return collection.query(**query_args)

    except Exception as e:
        logger.error(
            f"Vector DB query failed → {e}",
            extra={"request_id": request_id} if request_id else {}
        )
        return {}