# XPEL Paint Protection Kit Scraper

Scrapes product parts data from [xpel.com](https://www.xpel.com/paint-protection-kits) by traversing the full vehicle hierarchy — Region, Type, Year, Make, Model, Submodel — and extracting SKU, pricing, and installation details.

## Features

- **Hierarchical traversal** — walks the full Region → Type → Year → Make → Model → Submodel → Parts tree.
- **Structured output** — 8 data fields per part (SKU, Name, Price, Description, Image URL, Difficulty, etc.).
- **Region filtering** — scrape all regions or target a specific one.
- **Incremental saves** — writes CSV/JSON after each region to prevent data loss.

## Setup

```bash
pip install -r requirements.txt
```

## Usage

```bash
# Scrape all regions
python main.py

# Scrape a specific region
python main.py --region "United States"
```

## Output

Results saved to `output/`:
- `parts_output.csv` / `parts_output.json`

| Field | Description |
|---|---|
| SKU | Part number |
| Name | Product display name |
| Price | Formatted price |
| Description | Product description |
| Image Url | Product image URL |
| Special Note | Special installation notes |
| Difficulty | Installation difficulty rating |
| Footer Note | Additional notes |

## Project Structure

```
xpel-scraper/
├── main.py                 # CLI entry point with hierarchy traversal
├── scraper/
│   ├── client.py           # XPEL API client and region fetcher
│   └── parser.py           # Part item parsing and field extraction
├── requirements.txt
└── .gitignore
```
