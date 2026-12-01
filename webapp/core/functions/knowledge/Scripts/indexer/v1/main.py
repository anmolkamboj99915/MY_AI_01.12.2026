import os
from core.functions.logging.logger import logger

from .chunker import chunk_text
from .embedding import generate_embedding
from .storage import upsert_chunk, check_exists
from .utils import generate_chunk_id, build_metadata


def index_folder(folder, request_id=None):

    # ---------------- VALIDATION ----------------
    if not folder or not isinstance(folder, str) or not os.path.exists(folder):
        logger.error(
            f"Invalid folder for indexing → {folder}",
            extra={"request_id": request_id} if request_id else {}
        )
        return

    total_chunks = 0

    topic = os.path.basename(folder) if isinstance(folder, str) else ""
    topic = topic.lower()

    for root, _, files in os.walk(folder):
        for file in files:

            # skip non-text files
            if not file.endswith((".py", ".txt", ".md", ".html", ".css", ".js", ".json")):
                continue

            path = os.path.join(root, file)

            try:
                try:
                    with open(path, "r", encoding="utf8") as f:
                        text = f.read()
                except UnicodeDecodeError:
                    with open(path, "r", encoding="latin-1") as f:
                        text = f.read()

                # ---------------- FILE SAFETY ----------------
                if not text or not isinstance(text, str):
                    continue

                # limit file size (safety)
                text = text[:200000]

                if not text.strip():
                    logger.warning(
                        f"Empty file skipped → {path}",
                        extra={"request_id": request_id} if request_id else {}
                    )
                    continue

                chunks = chunk_text(text)

                for i, chunk in enumerate(chunks):

                    embedding = generate_embedding(chunk, path, i, request_id)

                    if embedding is None:
                        logger.debug(
                            f"Skipped chunk (embedding failed) → {path} [{i}]",
                            extra={"request_id": request_id} if request_id else {}
                        )
                        continue

                    unique_id = generate_chunk_id(path, i)
                    metadata = build_metadata(topic, path)

                    if check_exists(unique_id, request_id):
                        continue

                    success = upsert_chunk(
                        unique_id,
                        chunk,
                        embedding,
                        metadata,
                        request_id
                    )

                    if success:
                        total_chunks += 1

                logger.info(
                    f"Indexed file → {path} (chunks: {len(chunks)})",
                    extra={"request_id": request_id} if request_id else {}
                )

            except Exception as e:
                logger.error(
                    f"Skipped {path} → {e}",
                    extra={"request_id": request_id} if request_id else {}
                )

    logger.info(
        f"Indexing complete → total chunks: {total_chunks}",
        extra={"request_id": request_id} if request_id else {}
    )