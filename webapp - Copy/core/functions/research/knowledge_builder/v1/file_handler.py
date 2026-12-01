import os
from core.functions.logging.logger.logger import logger


def save_content(topic_path, topic, index, url, content):

    url = str(url or "")
    topic = str(topic or "topic")
    index = str(index)
    content = str(content or "")

    safe_url = url.replace("https://", "").replace("http://", "").replace("/", "_")
    safe_url = "".join(c for c in safe_url if c.isalnum() or c in ("_", "-"))
    safe_url = safe_url or "source"

    file_name = f"{topic}_{index}_{safe_url[:50]}.txt"
    file_path = os.path.join(topic_path, file_name)

    try:
        os.makedirs(topic_path, exist_ok=True)

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content[:20000].strip())

        logger.info(f"Saved knowledge file: {file_path}")
        return file_path

    except Exception as e:
        logger.error(f"Failed to save file [{file_path}] → {e}")
        return None