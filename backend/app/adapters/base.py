import abc
import logging
from typing import Any, Dict, List, Optional
import httpx
from app.core.config import settings
from app.core.security import validate_outbound_url

logger = logging.getLogger(__name__)

class BaseSourceAdapter(abc.ABC):
    source_id: str = "base"
    name: str = "Base Public Source"

    def __init__(self):
        self.timeout = settings.SOURCE_REQUEST_TIMEOUT_SECONDS

    def is_approved(self) -> bool:
        return self.source_id in settings.APPROVED_SOURCES

    async def safe_fetch(self, url: str, headers: Optional[Dict[str, str]] = None) -> Optional[Dict[str, Any]]:
        """
        Executes an HTTP GET request with SSRF egress validation and timeouts.
        Returns parsed JSON or None if request fails or is blocked.
        """
        if not self.is_approved():
            logger.warning(f"Source {self.source_id} is not in approved sources list.")
            return None

        if not validate_outbound_url(url):
            logger.error(f"SSRF Shield Blocked outbound request to prohibited URL: {url}")
            return None

        try:
            async with httpx.AsyncClient(timeout=self.timeout, follow_redirects=True) as client:
                res = await client.get(url, headers=headers or {"User-Agent": "NeuraxFootprintIntelligence/1.0"})
                if res.status_code == 200:
                    return res.json()
                elif res.status_code == 404:
                    return None
                elif res.status_code == 429:
                    logger.warning(f"Rate limited by {self.source_id} at {url}")
                    return None
                else:
                    logger.warning(f"Source {self.source_id} returned HTTP {res.status_code} for {url}")
                    return None
        except Exception as e:
            logger.warning(f"Failed to fetch from {self.source_id} ({url}): {e}")
            return None

    @abc.abstractmethod
    async def discover_profiles(self, query_name: str, context: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Discovers public profiles matching query_name and optional context hints.
        """
        pass
