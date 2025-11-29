import logging
import requests

logger = logging.getLogger("LINK_SHORTENER")

class LinkShortener:
    def __init__(self):
        self.api_url = "http://tinyurl.com/api-create.php"

    def shorten(self, long_url: str) -> str:
        """
        Shortens a URL using TinyURL (Free, no auth).
        """
        try:
            response = requests.get(self.api_url, params={"url": long_url})
            if response.status_code == 200:
                short_url = response.text
                logger.info(f"Shortened {long_url} -> {short_url}")
                return short_url
            else:
                logger.error(f"TinyURL failed: {response.status_code}")
                return long_url
        except Exception as e:
            logger.error(f"Error shortening link: {e}")
            return long_url
