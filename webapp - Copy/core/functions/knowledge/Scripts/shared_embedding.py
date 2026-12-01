from sentence_transformers import SentenceTransformer
import threading

_model = None
_lock = threading.Lock()

def get_model():
    global _model
    if _model is not None:
        return _model
    with _lock:
        if _model is None:
            _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model
