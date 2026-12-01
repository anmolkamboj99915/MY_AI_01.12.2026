import os
import hashlib
from urllib.parse import urlparse, urlunparse

from .path_handler import resolve_base_path, prepare_topic_path
from .scraper_handler import scrape_url
from .file_handler import save_content
from .index_handler import index_topic
from core.functions.logging.logger.logger import logger


class KnowledgeBuilder:
    def __init__(self, base_path=None):
        self.max_files_per_run = 300   # prevent heavy blocking
        self.enabled = True           # allow orchestrator to disable
        self.base_path = resolve_base_path(base_path)
        
        
    def _normalize_url(self, url):
        try:
            url = url.strip().lower()

            if not url.startswith(("http://", "https://")):
                url = "https://" + url   # 🔥 FIX

            parsed = urlparse(url)

            path = parsed.path.rstrip("/")

            return urlunparse((
                parsed.scheme,
                parsed.netloc,
                path,
                "",
                "",
                ""
            ))
        except Exception:
            return url.strip().lower()

    def build_from_urls(self, topic, urls):

        topic = str(topic or "general")
        
        if not self.enabled:
            logger.info("[KNOWLEDGE_BUILDER] Skipped (disabled)")
            return []

        if not urls or not isinstance(urls, (list, tuple, set)):
            logger.error(f"Invalid URLs input → {urls}")
            return []

        topic, topic_path, exists = prepare_topic_path(self.base_path, topic)

        if exists:
            logger.info(f"Topic already exists → updating: {topic}")

        saved_files = []
        
        seen = set()

        counter = 0
        for url in list(urls)[:self.max_files_per_run]:
            
            norm_url = self._normalize_url(url)

            if norm_url in seen:
                continue
            seen.add(norm_url)

            try:
                content = scrape_url(norm_url)

                if not content:
                    logger.warning(f"Skipping empty content → {norm_url}")
                    continue

                file_path = save_content(topic_path, topic, counter, norm_url, content)

                if file_path:
                    saved_files.append(file_path)
                    counter += 1

            except Exception as e:
                logger.error(f"Processing failed for URL [{norm_url}] → {e}")
                continue

        if saved_files:
            index_topic(topic_path, topic, saved_files)
        else:
            logger.warning(f"No files saved for topic [{topic}]")

        return saved_files
    
    def build_from_local_path(self, path):
        """
        Learn from local project folders/files
        """
        
        if not self.enabled:
            logger.info("[KNOWLEDGE_BUILDER] Skipped (disabled)")
            return []

        if not path or not isinstance(path, str):
            logger.error(f"Invalid local path → {path}")
            return []

        if not os.path.exists(path):
            logger.error(f"Path does not exist → {path}")
            return []

        # safe_path = path.replace(":", "").replace("\\", "_").replace("/", "_")
        normalized = os.path.normpath(path).lower()
        stable_hash = hashlib.md5(normalized.encode("utf-8")).hexdigest()[:12]
        topic = f"local_{stable_hash}"

        topic, topic_path, exists = prepare_topic_path(self.base_path, topic)

        if exists:
                logger.info(f"Topic already exists → updating: {topic}")

        saved_files = []

        try:
            counter = 0
            for root, dirs, files in os.walk(path):
                dirs.sort()      # 🔥 CRITICAL FIX
                files = sorted(files)

                for file in files:

                    if not file.lower().endswith((".py", ".js", ".ts", ".html", ".css")):
                        continue

                    full_path = os.path.join(root, file)

                    try:
                        with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
                            content = f.read()

                        if not content.strip():
                            continue
                        
                        file_path = save_content(
                            topic_path,
                            topic,
                            counter,
                            full_path,
                            content
                        )

                        if file_path:
                            saved_files.append(file_path)
                            counter += 1

                    except Exception as e:
                        logger.error(f"File read failed → {full_path} | {e}")
                        continue

                    # SAFETY LIMIT (VERY IMPORTANT)
                    if len(saved_files) >= self.max_files_per_run:
                        break

                if len(saved_files) >= self.max_files_per_run:
                    break

        except Exception as e:
            logger.error(f"Local path processing failed → {path} | {e}")
            return []

        if saved_files:
            index_topic(topic_path, topic, saved_files)
        else:
            logger.warning(f"No valid files found in [{path}]")

        return saved_files
    
    def trigger_learning(self, topic=None, urls=None, path=None):
        """
        NON-BLOCKING SAFE ENTRY

        Orchestrator will call this instead of direct build methods.
        This ensures:
        - controlled execution
        - no pipeline blocking
        - no loop creation
        """

        if not self.enabled:
            return

        try:
            if urls:
                self.build_from_urls(topic or "general", urls)

            elif path:
                self.build_from_local_path(path)

        except Exception as e:
            logger.error(f"[KNOWLEDGE_BUILDER] trigger failed → {e}")