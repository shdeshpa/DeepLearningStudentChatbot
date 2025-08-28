import requests
from loguru import logger
from typing import List
from parser.db_models.parser_datamodel import CrawledDocument


class Crawler:
    """Base crawler class for extracting paper information."""
    
    def __init__(self, base_url: str, source: str):
        self.base_url = base_url
        self.source = source
        if source != "sv_talks":
            self.headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }

        logger.info(f"{self.__class__.__name__} initialized")

    def crawl(self) -> List[CrawledDocument]:
        """
        Abstract method to be implemented by child classes.
        Should return a list of paper objects.
        """
        raise NotImplementedError("Crawl method must be implemented by child classes")

    def _make_request(self, url: str, timeout: int = 30) -> requests.Response:
        """Make HTTP request with error handling."""
        try:
            response = requests.get(url, headers=self.headers, timeout=timeout)
            response.raise_for_status()
            return response
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to fetch {url}: {e}")
            raise