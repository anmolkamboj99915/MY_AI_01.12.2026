import os
from core.functions.logging.logger.logger import logger


def resolve_base_path(base_path):

    if not base_path or not isinstance(base_path, str):
        BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        base_path = os.path.join(BASE_DIR, "knowledge")

    base_path = os.path.abspath(base_path)

    try:
        os.makedirs(base_path, exist_ok=True)
    except Exception as e:
        logger.error(f"Failed to create base knowledge directory → {e}")
        raise

    return base_path


def prepare_topic_path(base_path, topic):

    topic = str(topic or "general")
    topic = topic.replace(" ", "_").lower()
    topic = "".join(c for c in topic if c.isalnum() or c in ("_", "-"))
    topic = topic or "general"

    topic_path = os.path.join(base_path, topic)

    try:
        if os.path.exists(topic_path) and os.listdir(topic_path):
            return topic, topic_path, True
    except Exception:
        pass

    try:
        os.makedirs(topic_path, exist_ok=True)
        logger.info(f"Knowledge folder ready: {topic_path}")
    except Exception as e:
        logger.error(f"Failed to create topic folder [{topic}] → {e}")
        raise

    return topic, topic_path, False