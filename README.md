# YC Startups Scraper

A Python script to scrape Y Combinator's company directory, extracting company information and founder LinkedIn profiles.

## Features

- Fetches company data from Y Combinator's Algolia-powered directory
- Scrapes individual company pages for founder LinkedIn URLs
- Parallel processing for faster scraping
- Exports data to CSV format
- Filters out non-founder LinkedIn profiles

## Project Structure

```
yc-startups-scraper/
├── main.py              # Main entry point
├── scraper.py           # Core scraping functions
├── config.py            # Configuration constants
├── requirements.txt     # Python dependencies
├── README.md            # This file
├── LICENSE              # MIT License
├── .gitignore           # Git ignore rules
└── yc_startups.csv      # Output data (generated)
```

## Installation

1. Clone this repository:
```bash
git clone https://github.com/yourusername/yc-startups-scraper.git
cd yc-startups-scraper
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

Run the scraper:
```bash
python main.py
```

This will scrape 500 companies by default and save the results to `yc_startups.csv`.

To scrape a different number of companies, modify the `target_count` in `main.py`:
```python
target_count = 1000  # Scrape 1000 companies
```

## Output Format

The CSV file contains the following columns:
- **Company Name**: Name of the startup
- **Batch**: YC batch (e.g., Summer 2023)
- **Short Description**: One-liner description
- **Founder Name(s)**: Founder names separated by "; "
- **Founder LinkedIn URL(s)**: LinkedIn URLs separated by "; "

## Requirements

- Python 3.7+
- Internet connection for scraping

## Dependencies

- requests: HTTP requests
- beautifulsoup4: HTML parsing
- pandas: Data manipulation and CSV export

## Notes

- The scraper respects rate limits with built-in delays
- Uses parallel processing (10 threads) for efficient scraping
- Filters out recruitment/hiring LinkedIn profiles
- May take 1-2 minutes to complete depending on network speed

## Legal Notice

This scraper is for educational purposes only. Please respect Y Combinator's terms of service and robots.txt. Do not use for commercial purposes without permission.