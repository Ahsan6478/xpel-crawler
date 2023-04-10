"""XPEL API client — queries the SearchCoverageOption service."""

import logging
import urllib.parse

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

BASE_URL = "https://www.xpel.com"
API_URL = f"{BASE_URL}/secure/services/SearchCoverageOption.Service.ss"
KITS_URL = f"{BASE_URL}/paint-protection-kits"

HEADERS = {
    "x-requested-with": "XMLHttpRequest",
    "x-sc-touchpoint": "shopping",
}


class XpelClient:
    """Client for the XPEL coverage option API."""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(HEADERS)

    def fetch_regions(self) -> list[str]:
        """Fetch all available regions from the main page dropdown."""
        resp = self.session.get(KITS_URL, timeout=30)
        resp.raise_for_status()

        soup = BeautifulSoup(resp.text, "html.parser")
        select = soup.find("select", {"name": "region"})
        if not select:
            return []

        regions = [
            opt.text.strip()
            for opt in select.find_all("option")
            if opt.text.strip()
        ]
        logger.info("Found %d regions", len(regions))
        return regions

    def query(self, params: dict) -> dict:
        """Query the XPEL coverage API with the given parameters.

        Args:
            params: Dict of query parameters.

        Returns:
            Parsed JSON response dict.
        """
        url = f"{API_URL}?{urllib.parse.urlencode(params, safe='()')}"
        try:
            resp = self.session.get(url, timeout=30)
            resp.raise_for_status()
            return resp.json()
        except requests.RequestException as e:
            logger.error("API request failed: %s", e)
            return {}
        except ValueError as e:
            logger.error("Invalid JSON response: %s", e)
            return {}

    def fetch_hierarchy_values(self, params: dict, expected_type: str) -> list[str]:
        """Query API and extract values if the response type matches.

        Args:
            params: Query parameters.
            expected_type: Expected 'type' field (e.g., 'type', 'year', 'make').

        Returns:
            List of value strings, or empty list.
        """
        data = self.query(params)
        if data.get("type") == expected_type:
            return data.get("values", [])
        return []

    def fetch_parts(self, params: dict) -> list[dict]:
        """Fetch actual parts/products for a fully specified vehicle.

        Args:
            params: Full parameter chain including submodel/series.

        Returns:
            List of item dicts from the API.
        """
        params["isGettingResults"] = "true"
        data = self.query(params)
        return data.get("items", [])
