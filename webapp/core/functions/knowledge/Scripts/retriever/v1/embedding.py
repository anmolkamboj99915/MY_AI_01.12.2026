from sentence_transformers import SentenceTransformer
from core.functions.logging.logger import logger
import threading


_model = None
_model_lock = threading.Lock()


def get_model():
    global _model

    if _model is not None:
        return _model

    try:
        with _model_lock:
            if _model is None:
                _model = SentenceTransformer("all-MiniLM-L6-v2")
        return _model

    except Exception as e:
        logger.error(f"[Embedding] Model load failed → {e}")
        return None


def generate_embedding(query, request_id=None):

    try:
        # ---------------- VALIDATION ----------------
        if not isinstance(query, str) or not query.strip():
            return None

        # limit query size (safety)
        query = query[:2000]

        model = get_model()
        if model is None:
            return None

        # match indexer settings
        embedding = model.encode(
            query,
            normalize_embeddings=True,
            convert_to_numpy=True
        )

        return embedding.tolist()

    except Exception as e:
        logger.error(
            f"Embedding failed → {e}",
            extra={"request_id": request_id} if request_id else {}
        )
        return None