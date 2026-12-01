import requests
from bs4 import BeautifulSoup
from core.functions.logging.logger.logger import logger


def doc_scrape(url):

    if not url or not isinstance(url, str):
        logger.error(f"Invalid URL provided → {url}")
        return ""

    try:
        response = None

        for attempt in range(2):
            try:
                response = requests.get(
                    url,
                    headers={"User-Agent": "Mozilla/5.0"},
                    timeout=10
                )
                response.raise_for_status()
                break
            except Exception:
                if attempt == 1:
                    raise

        html = response.text or response.content.decode(errors="ignore")

        soup = BeautifulSoup(html, "html.parser")

        # remove scripts and styles
        for tag in soup(["script", "style"]):
            tag.decompose()

        text = soup.get_text(separator="\n")

        # clean empty lines
        lines = [line.strip() for line in text.splitlines() if line.strip()]

        clean_text = "\n".join(lines)[:10000]

        logger.info(f"Scraped successfully: {url}")

        return clean_text.strip()

    except Exception as e:
        logger.error(f"Scrape failed [{url}] → {e}")
        return ""