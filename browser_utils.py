from playwright.sync_api import sync_playwright
import re
from urllib.parse import urljoin, urlparse

class BrowserUtils:
    def __init__(self, headless=True):
        self.headless = headless

    def get_page_data(self, url):
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=self.headless)
            context = browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
            )
            page = context.new_page()
            try:
                print(f"Navigating to {url}...")
                page.goto(url, wait_until="domcontentloaded", timeout=60000)
                page.wait_for_timeout(4000)

                # Try to expand common UI elements that might hide staff info
                try:
                    # Look for buttons/links that might expand content
                    selectors = [
                        "button:has-text('Staff')",
                        "button:has-text('Directory')",
                        ".accordion-header",
                        ".plus-icon",
                        "a:has-text('Show More')",
                        ".load-more"
                    ]
                    for sel in selectors:
                        elements = page.locator(sel)
                        count = elements.count()
                        for i in range(min(count, 10)):
                            try:
                                if elements.nth(i).is_visible():
                                    elements.nth(i).click(timeout=2000)
                                    page.wait_for_timeout(500)
                            except:
                                continue
                except:
                    pass

                # Scroll to bottom slowly to trigger lazy loading / JS renders
                for _ in range(8):
                    page.evaluate("window.scrollBy(0, window.innerHeight)")
                    page.wait_for_timeout(500)

                html = page.content()
                text = page.evaluate("document.body.innerText")

                links = page.evaluate("""() => {
                    const anchors = Array.from(document.querySelectorAll('a'));
                    return anchors.map(a => ({
                        text: a.innerText.trim(),
                        href: a.href
                    })).filter(a => a.href && a.href.startsWith('http'));
                }""")

                return {
                    "html": html,
                    "text": text,
                    "links": links,
                    "final_url": page.url
                }
            except Exception as e:
                print(f"Error loading {url}: {e}")
                return None
            finally:
                browser.close()

    def find_directory_links(self, links, base_url):
        keywords = ["staff", "directory", "faculty", "employees", "our team", "teachers", "personnel", "department"]
        found = []
        seen_hrefs = set()

        parsed_base = urlparse(base_url)
        # Extract the main part of the domain to allow subdomains or related domains (districts)
        parts = parsed_base.netloc.split('.')
        base_domain = ".".join(parts[-2:]) if len(parts) >= 2 else parsed_base.netloc

        for link in links:
            href = link['href']
            text = link['text'].lower()

            parsed_href = urlparse(href)
            href_domain = parsed_href.netloc

            # Heuristic: stay within the same general organization domain
            if base_domain not in href_domain:
                continue

            if href in seen_hrefs:
                continue

            score = 0
            href_lower = href.lower()

            # Exact matches get high priority
            if "staff-directory" in href_lower or "staff_directory" in href_lower:
                score += 20

            for kw in keywords:
                if kw in text:
                    score += 10
                if kw in href_lower:
                    score += 5

            # Penalize very deep links unless they have strong keywords
            if len(href.split('/')) > 7:
                score -= 5

            if score > 0:
                found.append((href, score))
                seen_hrefs.add(href)

        found.sort(key=lambda x: x[1], reverse=True)
        return [f[0] for f in found]
