"""XPEL Paint Protection Kit scraper.

Scrapes product parts data from xpel.com by traversing the full vehicle
hierarchy: Region → Type → Year → Make → Model → Submodel → Parts.

Usage:
    python main.py                          # Scrape all regions
    python main.py --region "United States" # Specific region only
"""

import argparse
import logging
from pathlib import Path

import pandas as pd

from scraper import XpelClient, parse_parts

OUTPUT_DIR = Path(__file__).parent / "output"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("scraper.log", mode="w"),
    ],
)
logger = logging.getLogger("xpel")


def scrape_all(client: XpelClient, regions: list[str]) -> list[dict]:
    """Walk the full hierarchy for each region and collect all parts."""
    all_parts = []

    for region in regions:
        logger.info("=== Region: %s ===", region)
        params = {"n": "3", "region": region}

        types = client.fetch_hierarchy_values(params, "type")
        for vtype in types:
            params["type"] = vtype
            logger.info("  Type: %s", vtype)

            years = client.fetch_hierarchy_values(dict(params), "year")
            for year in years:
                params["year"] = year

                makes = client.fetch_hierarchy_values(dict(params), "make")
                for make in makes:
                    params["make"] = make
                    logger.info("    %s > %s > %s", year, make, vtype)

                    models = client.fetch_hierarchy_values(dict(params), "model")
                    for model in models:
                        params["model"] = model

                        submodels = client.fetch_hierarchy_values(dict(params), "submodel")
                        if not submodels:
                            # No submodels — fetch parts directly
                            params["submodel"] = "None"
                            params["series"] = "None"
                            parts = _fetch_and_parse(client, dict(params))
                            all_parts.extend(parts)
                        else:
                            for submodel in submodels:
                                params["submodel"] = submodel
                                params["series"] = "None"
                                parts = _fetch_and_parse(client, dict(params))
                                all_parts.extend(parts)

                        # Clean model-level params for next iteration
                        params.pop("submodel", None)
                        params.pop("series", None)
                        params.pop("model", None)

                    params.pop("make", None)
                params.pop("year", None)
            params.pop("type", None)

        # Incremental save after each region
        if all_parts:
            _save(all_parts)

    return all_parts


def _fetch_and_parse(client: XpelClient, params: dict) -> list[dict]:
    """Fetch parts for a fully specified vehicle and parse them."""
    items = client.fetch_parts(params)
    if items:
        records = parse_parts(items)
        logger.debug("Fetched %d parts for %s %s %s",
                      len(records), params.get("make"), params.get("model"), params.get("submodel"))
        return records
    return []


def _save(records: list[dict]):
    """Save records to CSV."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(records)
    df.to_csv(OUTPUT_DIR / "parts_output.csv", index=False)
    df.to_json(OUTPUT_DIR / "parts_output.json", orient="records", indent=2)


def main():
    parser = argparse.ArgumentParser(description="Scrape XPEL paint protection kit data")
    parser.add_argument("--region", type=str, help="Scrape a specific region only")
    args = parser.parse_args()

    client = XpelClient()

    if args.region:
        regions = [args.region]
    else:
        regions = client.fetch_regions()

    logger.info("Scraping %d region(s)...", len(regions))
    all_parts = scrape_all(client, regions)
    logger.info("Complete. Total parts: %d", len(all_parts))


if __name__ == "__main__":
    main()
