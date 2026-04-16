# STEM Teacher Scraper

An autonomous tool to gather STEM teacher details from school websites.

## Features
- Automatically discovers "Staff Directory" pages.
- Extracts Name, Email, Role/Subject using AI (HackClub AI).
- Identifies STEM-related subjects (Science, Math, Tech, Engineering).
- Enriches data with school mailing address.
- Exports to CSV.

## Requirements
- Python 3.10+
- Playwright
- HackClub AI API Key

## Installation
\`\`\`bash
pip install -r requirements.txt
playwright install chromium
\`\`\`

## Usage
\`\`\`bash
python3 main.py <school_url1> <school_url2> ...
\`\`\`

The results will be saved to \`stem_teachers.csv\`.

## How it works
1. **Discovery**: Navigates to the home page and uses heuristics/AI to find directory or staff links.
2. **Extraction**: Uses Playwright to load pages (handling JS/lazy-loading) and extracts text content.
3. **AI Analysis**: Sends text chunks to HackClub AI (Qwen-3 32B) to identify STEM teachers and their details.
4. **Deduplication**: Aggregates results from multiple potential directory pages and deduplicates by name.
5. **Enrichment**: Extracts the school's physical address from home page footers.
