import { chromium, Browser, BrowserContext, Page } from "playwright";
import { URL } from "url";

export class BrowserUtils {
  private headless: boolean;

  constructor(headless: boolean = true) {
    this.headless = headless;
  }

  async getPageData(url: string) {
    const browser: Browser = await chromium.launch({ headless: this.headless });
    const context: BrowserContext = await browser.newContext({
      userAgent: "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    });
    const page: Page = await context.newPage();

    try {
      console.log(`Navigating to ${url}...`);
      await page.goto(url, { waitUntil: "domcontentloaded", timeout: 60000 });
      await page.waitForTimeout(4000);

      // Simple expander clicker
      const selectors = [
        "button:has-text('Staff')",
        "button:has-text('Directory')",
        ".accordion-header",
        "a:has-text('Show More')",
      ];

      for (const sel of selectors) {
        try {
          const locators = page.locator(sel);
          const count = await locators.count();
          for (let i = 0; i < Math.min(count, 5); i++) {
            if (await locators.nth(i).isVisible()) {
              await locators.nth(i).click({ timeout: 2000 });
              await page.waitForTimeout(500);
            }
          }
        } catch (e) {}
      }

      for (let i = 0; i < 5; i++) {
        await page.evaluate(() => window.scrollBy(0, window.innerHeight));
        await page.waitForTimeout(500);
      }

      const html = await page.content();
      const text = await page.evaluate(() => document.body.innerText);
      const links = await page.evaluate(() => {
        const anchors = Array.from(document.querySelectorAll("a"));
        return anchors
          .map((a) => ({
            text: a.innerText.trim(),
            href: a.href,
          }))
          .filter((a) => a.href && a.href.startsWith("http"));
      });

      return { html, text, links, finalUrl: page.url() };
    } catch (error) {
      console.error(`Error loading ${url}:`, error);
      return null;
    } finally {
      await browser.close();
    }
  }

  findDirectoryLinks(links: { text: string; href: string }[], baseUrl: string) {
    const keywords = ["staff", "directory", "faculty", "employees", "our team", "teachers", "personnel", "department"];
    const found: { href: string; score: number }[] = [];
    const seenHrefs = new Set<string>();

    const parsedBase = new URL(baseUrl);
    const domainParts = parsedBase.hostname.split(".");
    const baseDomain = domainParts.slice(-2).join(".");

    for (const link of links) {
      const href = link.href;
      const text = link.text.toLowerCase();

      try {
        const parsedHref = new URL(href);
        if (!parsedHref.hostname.endsWith(baseDomain)) continue;
        if (seenHrefs.has(href)) continue;

        let score = 0;
        const hrefLower = href.toLowerCase();

        if (hrefLower.includes("staff-directory") || hrefLower.includes("staff_directory")) {
          score += 20;
        }

        for (const kw of keywords) {
          if (text.includes(kw)) score += 10;
          if (hrefLower.includes(kw)) score += 5;
        }

        if (score > 0) {
          found.push({ href, score });
          seenHrefs.add(href);
        }
      } catch (e) {}
    }

    return found.sort((a, b) => b.score - a.score).map((f) => f.href);
  }
}
