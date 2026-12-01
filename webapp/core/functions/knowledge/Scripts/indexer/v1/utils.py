import hashlib


def generate_chunk_id(path, index):

    if not isinstance(path, str):
        path = str(path or "")

    # normalize path for consistency
    normalized_path = path.replace("\\", "/").lower()

    if not isinstance(index, int):
        index = 0

    raw_id = f"{normalized_path}_{index}"

    return hashlib.md5(raw_id.encode()).hexdigest()


def build_metadata(topic, path):

    if not isinstance(path, str):
        path = str(path or "")

    normalized_path = path.replace("\\", "/").lower()

    if "projects_100_angela" in normalized_path:
        source_type = "external_projects"
    else:
        source_type = "internal_projects"

    return {
        "topic": topic if isinstance(topic, str) else str(topic or ""),
        "source": path,
        "type": "documentation",
        "source_type": source_type
    }