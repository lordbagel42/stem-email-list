import { Command } from "commander";
import { AIClient } from "./aiClient";
import { BrowserUtils } from "./browserUtils";
import { DataExtractor, Teacher } from "./extractor";
import Papa from "papaparse";
import fs from "fs";

const program = new Command();

program
  .name("stem-scraper")
  .description("CLI tool to scrape STEM teachers from school websites")
  .version("1.0.0")
  .argument("<urls...>", "School website URLs")
  .option("-o, --output <file>", "Output CSV file", "stem_teachers.csv")
  .action(async (urls: string[], options) => {
    const aiClient = new AIClient();
    const browserUtils = new BrowserUtils(true);
    const extractor = new DataExtractor(aiClient);

    for (const url of urls) {
      try {
        console.log(`\nProcessing school: ${url}`);
        const homeData = await browserUtils.getPageData(url);
        if (!homeData) {
          console.error(`Failed to load ${url}`);
          continue;
        }

        let dirLinks = browserUtils.findDirectoryLinks(homeData.links, url);

        const moreLinks = homeData.links
          .filter(l => ["contact", "about", "department", "staff", "faculty"].some(kw => l.text.toLowerCase().includes(kw)))
          .map(l => l.href);

        const potentialUrls = [...new Set([...dirLinks, ...moreLinks])].slice(0, 8);
        if (potentialUrls.length === 0) potentialUrls.push(url);

        const allTeachers: Teacher[] = [];
        const seenNames = new Set<string>();

        for (const dUrl of potentialUrls) {
          console.log(`Accessing Directory: ${dUrl}`);
          const dirData = await browserUtils.getPageData(dUrl);
          if (!dirData) continue;

          const teachers = await extractor.extractTeachers(dirData.text);
          console.log(`Extracted ${teachers.length} teachers from ${dUrl}`);

          for (const t of teachers) {
              if (t.name && !seenNames.has(t.name.toLowerCase())) {
                  t.source_url = dUrl;
                  allTeachers.push(t);
                  seenNames.add(t.name.toLowerCase());
              }
          }
          if (allTeachers.length > 40) break;
        }

        const address = await extractor.extractSchoolAddress(homeData.text);

        const finalTeachers = allTeachers.map(t => ({
            ...t,
            school_address: address,
            school_website: url
        }));

        if (finalTeachers.length > 0) {
            const fileExists = fs.existsSync(options.output);
            const csv = Papa.unparse(finalTeachers, { header: !fileExists || fs.statSync(options.output).size === 0 });
            fs.appendFileSync(options.output, csv + "\n");
            console.log(`Saved ${finalTeachers.length} teachers from ${url}`);
        } else {
            console.log(`No STEM teachers found for ${url}`);
        }

      } catch (error) {
        console.error(`Error processing ${url}:`, error);
      }
    }

    console.log(`\nDone. Results saved to ${options.output}`);
  });

program.parse();
