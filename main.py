import sys
import pandas as pd
from browser_utils import BrowserUtils
from extractor import DataExtractor
from ai_client import AIClient
import time
from urllib.parse import urlparse, urljoin
import os

def process_school(url, browser_utils, extractor):
    print(f"\nProcessing school: {url}")

    # 1. Get Home Page
    home_data = browser_utils.get_page_data(url)
    if not home_data:
        print(f"Failed to load home page for {url}")
        return []

    # 2. Find Directory Page
    dir_links = browser_utils.find_directory_links(home_data['links'], url)

    potential_urls = []
    if dir_links:
        potential_urls.extend(dir_links[:3])

    # Look for "Contact", "About", "Departments", "Staff", "Faculty"
    more_links = [l['href'] for l in home_data['links'] if any(kw in l['text'].lower() for kw in ["contact", "about", "department", "staff", "faculty"])]
    for ml in more_links:
        if ml not in potential_urls:
            potential_urls.append(ml)

    # Dedup and limit
    potential_urls = list(dict.fromkeys(potential_urls))[:10]

    all_teachers = []
    seen_names = set()

    for d_url in potential_urls:
        print(f"Accessing Directory: {d_url}")
        dir_data = browser_utils.get_page_data(d_url)
        if not dir_data: continue

        teachers = extractor.extract_teachers(dir_data['text'])
        print(f"Extracted {len(teachers)} potential STEM teachers from {d_url}.")

        for t in teachers:
            name = t.get('name')
            if name and name not in seen_names:
                t['source_url'] = d_url
                all_teachers.append(t)
                seen_names.add(name)

        # If we found a lot of teachers, we probably hit the main directory
        if len(all_teachers) > 40:
             break

    # Extract Address
    address = extractor.extract_school_address(home_data['text'])
    print(f"Extracted address: {address}")

    for t in all_teachers:
        t['school_address'] = address
        t['school_website'] = url

    return all_teachers

def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py <school_url1> <school_url2> ...")
        return

    urls = sys.argv[1:]

    browser_utils = BrowserUtils(headless=True)
    ai_client = AIClient()
    extractor = DataExtractor(ai_client)

    output_file = "stem_teachers.csv"

    # Process one by one and append to CSV to avoid losing data on timeout
    for url in urls:
        try:
            teachers = process_school(url, browser_utils, extractor)
            if teachers:
                df = pd.DataFrame(teachers)
                if not os.path.isfile(output_file):
                    df.to_csv(output_file, index=False)
                else:
                    df.to_csv(output_file, mode='a', header=False, index=False)
                print(f"Saved {len(teachers)} teachers from {url}")
        except Exception as e:
            print(f"Error processing {url}: {e}")

    print(f"\nProcessing complete. Results in {output_file}")

if __name__ == "__main__":
    main()
