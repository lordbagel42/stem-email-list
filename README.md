# STEM Teacher Scraper CLI

A production-grade autonomous tool built with Bun, TypeScript, and Playwright to gather STEM teacher details from school websites.

## Features
- **Autonomous Discovery**: Uses heuristics and AI to locate staff directories and department pages.
- **Deep Extraction**: Leverages Playwright to handle JS-heavy sites and lazy-loading.
- **AI-Powered**: Uses HackClub AI (Qwen-3 32B) to intelligently parse teacher names, emails, and roles from raw text.
- **STEM Filtering**: Automatically identifies and focuses on Science, Technology, Engineering, and Math educators.
- **Incremental Saving**: Saves results to CSV school-by-school to prevent data loss.

## Installation

Ensure you have [Bun](https://bun.sh) installed.

\`\`\`bash
bun install
npx playwright install chromium
\`\`\`

## Configuration

Set your HackClub AI API key as an environment variable:

\`\`\`bash
export HACKCLUB_AI_KEY=your_key_here
\`\`\`

## Usage

Run the tool by providing school website URLs:

\`\`\`bash
bun start https://tjhsst.fcps.edu/ https://www.bxscience.edu/
\`\`\`

Options:
- \`-o, --output <file>\`: Specify output CSV file (default: \`stem_teachers.csv\`)

## Build

To build a standalone binary:

\`\`\`bash
bun run build
./stem-scraper https://example-school.edu
\`\`\`
