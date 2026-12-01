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

                # ensure path exists
                os.makedirs(db_path, exist_ok=True)

                _client = chromadb.PersistentClient(path=db_path)
                _collection = _client.get_or_create_collection("code_knowledge")

        return _collection

    except Exception as e:
        logger.error(f"[Chroma] Initialization failed → {e}")
        return None


def check_exists(unique_id, request_id=None):

    try:
        if not unique_id:
            return False

        collection = get_collection()
        if collection is None:
            return False

        existing = collection.get(ids=[unique_id])
        return bool(existing and existing.get("ids"))

    except Exception as e:
        logger.error(
            f"Existence check failed [{unique_id}] → {e}",
            extra={"request_id": request_id} if request_id else {}
        )
        return False


def upsert_chunk(unique_id, chunk, embedding, metadata, request_id=None):

    try:
        # ---------------- VALIDATION ----------------
        if not unique_id or not isinstance(unique_id, str):
            return False

        if not chunk or not isinstance(chunk, str):
            return False

        if not embedding or not isinstance(embedding, (list, tuple)):
            return False

        if not isinstance(metadata, dict):
            metadata = {}

        collection = get_collection()
        if collection is None:
            return False

        collection.upsert(
            documents=[chunk],
            embeddings=[embedding],
            ids=[unique_id],
            metadatas=[metadata]
        )

        return True

    except Exception as e:
        logger.error(
            f"Upsert failed [{unique_id}] → {e}",
            extra={"request_id": request_id} if request_id else {}
        )
        return False