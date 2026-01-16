#!/usr/bin/env python3
"""
Y Combinator Startups Scraper

Main entry point for scraping YC company data and founder LinkedIn profiles.
"""

import pandas as pd
from scraper import scrape_yc


def main():
    """Run the YC scraper and save results to CSV."""
    print("Y Combinator Startups Scraper")
    print("=" * 40)

    # Scrape 500 companies by default
    target_count = 500
    print(f"Scraping {target_count} companies...")

    scraped_data = scrape_yc(target_count)

    if scraped_data:
        # Save to CSV
        df = pd.DataFrame(scraped_data)
        output_file = "yc_startups.csv"
        df.to_csv(output_file, index=False)
        print(f"\nTask Complete! Data saved to {output_file}")
        print(f"Total companies scraped: {len(scraped_data)}")
    else:
        print("No data scraped. Check for errors above.")


if __name__ == "__main__":
    main()