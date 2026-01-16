import requests
from bs4 import BeautifulSoup
import time
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from config import HEADERS, ALGOLIA_URL, ALGOLIA_HEADERS


def fetch_companies_from_algolia(target_count=500):
    """Fetch YC companies using Algolia API."""
    companies = []
    seen = set()
    page = 0

    print(f"Fetching {target_count} companies from Algolia API...")

    while len(companies) < target_count:
        payload = {
            "requests": [{
                "indexName": "YCCompany_production",
                "params": f"hitsPerPage=1000&page={page}&query="
            }]
        }

        try:
            response = requests.post(ALGOLIA_URL, headers=ALGOLIA_HEADERS, json=payload, timeout=10)
            response.raise_for_status()
            data = response.json()
            hits = data["results"][0]["hits"]

            if not hits:
                break

            for hit in hits:
                slug = hit.get("slug")
                if not slug or slug in seen:
                    continue
                seen.add(slug)

                companies.append({
                    "name": hit.get("name", ""),
                    "batch": hit.get("batch", ""),
                    "description": hit.get("one_liner", ""),
                    "slug": slug
                })

                if len(companies) >= target_count:
                    break

            page += 1
            time.sleep(0.3)  # Rate limiting

        except Exception as e:
            print(f"Error fetching page {page}: {e}")
            break

    print(f"Successfully fetched {len(companies)} companies")
    return companies


def scrape_founder_linkedin(slug):
    """Scrape founder LinkedIn URLs from individual company page."""
    url = f"https://www.ycombinator.com/companies/{slug}"

    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')

        founders = []
        seen_links = set()

        # Find LinkedIn profile links
        linkedin_links = soup.find_all("a", href=lambda x: x and 'linkedin.com/in/' in x)

        for a in linkedin_links:
            link = a.get("href", "").split("?")[0]
            link = link.replace("http://", "https://")
            if not link.startswith("https://www."):
                link = link.replace("https://", "https://www.")

            if link in seen_links:
                continue
            seen_links.add(link)

            # Extract name
            name = a.get_text(strip=True)
            if not name:
                parent = a.parent
                if parent:
                    prev_sibling = parent.find_previous_sibling()
                    if prev_sibling:
                        name = prev_sibling.get_text(strip=True)

            # Filter out non-founders
            if not name or len(name.split()) > 3 or any(keyword in name.lower() for keyword in ["recruit", "hiring", "join", "careers"]):
                continue

            founders.append((name, link))

        return founders

    except Exception as e:
        print(f"Error scraping {slug}: {e}")
        return []


def process_company(company_data, index, stats, lock):
    """Process a single company - thread-safe."""
    with lock:
        stats["attempted"] += 1

    name = company_data["name"]
    slug = company_data["slug"]
    batch = company_data["batch"]
    description = company_data["description"]

    print(f"[{stats['attempted']}] Processing: {name}")

    founders = scrape_founder_linkedin(slug)

    if not founders:
        with lock:
            stats["no_founders"] += 1
        return None

    founder_names = "; ".join(f[0] for f in founders)
    linkedin_urls = "; ".join(f[1] for f in founders)

    with lock:
        stats["success"] += 1

    return {
        "Company Name": name,
        "Batch": batch,
        "Short Description": description,
        "Founder Name(s)": founder_names,
        "Founder LinkedIn URL(s)": linkedin_urls
    }


def scrape_yc(target_count=500):
    """Main scraping function with parallel processing."""
    # Fetch companies
    companies = fetch_companies_from_algolia(target_count)
    if not companies:
        print("Failed to fetch companies")
        return []

    # Process companies in parallel
    results = []
    stats = {"attempted": 0, "success": 0, "no_founders": 0}
    lock = threading.Lock()

    print(f"\nProcessing {len(companies)} companies with parallel scraping...")

    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = [executor.submit(process_company, comp, i, stats, lock) for i, comp in enumerate(companies)]

        for future in as_completed(futures):
            result = future.result()
            if result:
                results.append(result)

    print(f"\nCompleted! Success: {stats['success']}, No founders: {stats['no_founders']}")
    return results