def chunk_text(text, chunk_size=500, max_chunks=200):

    # ---------------- VALIDATION ----------------
    if not text or not isinstance(text, str):
        return []

    if not isinstance(chunk_size, int) or chunk_size <= 0:
        chunk_size = 500

    if not isinstance(max_chunks, int) or max_chunks <= 0:
        return []

    # ---------------- CHUNKING ----------------
    lines = text.splitlines()
    chunks = []
    current_chunk = []
    current_word_count = 0

    for line in lines:

        words_in_line = len(line.split())
        current_chunk.append(line)
        current_word_count += words_in_line

        # approximate size control
        if current_word_count >= chunk_size:
            chunk = "\n".join(current_chunk).strip()

            if chunk:
                chunks.append(chunk)

            current_chunk = []
            current_word_count = 0

        if len(chunks) >= max_chunks:
            break

    # ---------------- FINAL CHUNK ----------------
    if current_chunk and len(chunks) < max_chunks:
        chunk = "\n".join(current_chunk).strip()
        if chunk:
            chunks.append(chunk)

    return chunks