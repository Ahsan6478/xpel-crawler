"""Parse XPEL API part items into flat records."""

import logging
import re

logger = logging.getLogger(__name__)

_PRICE_RE = re.compile(r"[\d]+[.,\d]+")


def parse_parts(items: list[dict]) -> list[dict]:
    """Extract structured records from raw API part items.

    Args:
        items: List of item dicts from the XPEL API.

    Returns:
        List of flat dicts with SKU, Name, Price, etc.
    """
    records = []
    for item in items:
        price_raw = item.get("onlinecustomerprice_formatted", "")
        price_match = _PRICE_RE.search(price_raw)
        price = f"${price_match.group()}" if price_match else ""

        image_url = ""
        try:
            image_url = item["itemimages_detail"]["urls"][0]["url"]
        except (KeyError, IndexError, TypeError):
            pass

        records.append({
            "SKU": item.get("partNumber", ""),
            "Name": item.get("storedisplayname2", ""),
            "Price": price,
            "Description": item.get("description", ""),
            "Image Url": image_url,
            "Special Note": item.get("specialNote", ""),
            "Difficulty": item.get("difficulty", ""),
            "Footer Note": item.get("footerNote", ""),
        })

    return records
