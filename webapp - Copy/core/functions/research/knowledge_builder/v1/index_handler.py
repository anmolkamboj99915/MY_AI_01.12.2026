import os
from core.functions.knowledge.Scripts.indexer.indexer import index_folder
from core.functions.logging.logger.logger import logger


def index_topic(topic_path, topic, saved_files=None):

    topic = str(topic or "unknown")

    if not topic_path or not isinstance(topic_path, str):
        logger.error(f"Invalid topic_path → {topic_path}")
        return False

    if not os.path.exists(topic_path):
        logger.error(f"Topic path does not exist → {topic_path}")
        return False

    if saved_files is not None and not saved_files:
        logger.warning(f"No files saved for topic [{topic}]")

    try:
        logger.info(f"Indexing knowledge → {topic}")
        index_folder(topic_path)
        logger.info(f"Knowledge indexed for topic: {topic}")
        return True

    except Exception as e:
        logger.error(f"Indexing failed for topic [{topic}] → {e}")
        return False