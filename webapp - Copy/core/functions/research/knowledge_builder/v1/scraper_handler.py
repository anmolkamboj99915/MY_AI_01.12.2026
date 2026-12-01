from core.functions.research.doc_scrapper.doc_scrapper import doc_scrape
from core.functions.logging.logger.logger import logger


def scrape_url(url):

    if not url or not isinstance(url, str):
        logger.error(f"Invalid URL → {url}")
        return None

    logger.info(f"Scraping: {url}")

    try:
        content = doc_scrape(url)
    except Exception as e:
        logger.error(f"Scraping failed [{url}] → {e}")
        return None

    content = str(content or "").strip()

    if not content or len(content) < 200:
        logger.warning(f"Low quality content skipped: {url}")
        return None

    return content