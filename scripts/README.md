# Research collection scripts

These scripts provide a first, deliberately conservative data-ingestion layer. They preserve provenance and do not claim that collected material proves demand or commercial viability.

## Requirements

- Python 3.10+
- No third-party Python packages required

## 1. Collect RSS/Atom feeds

Create a JSON file containing valid RSS or Atom feed URLs. Start from \`config/feeds.example.json\`, but verify each feed URL before use.

\`\`\`bash
python scripts/collect_rss.py --feeds config/feeds.example.json --out data/raw/news.jsonl
\`\`\`

The collector stores feed title, link, summary, publication date, feed URL and collection timestamp. It does not download full articles. New entries are deduplicated by URL (or title/date when no URL exists).

## 2. Import CSV exports

Use this for Google Trends exports, Keyword Planner exports, public datasets, or manually downloaded competitor/pricing research.

\`\`\`bash
python scripts/import_csv.py research.csv \
  --source-name "Google Trends" \
  --source-url "https://trends.google.com/" \
  --out data/processed/search-demand.jsonl
\`\`\`

Keep the original CSV. Each imported row includes the original filename, SHA-256 of the source file, row number and collection timestamp.

## 3. Inspect a dataset

\`\`\`bash
python scripts/summarize_dataset.py data/processed/search-demand.jsonl
\`\`\`

## Data discipline

- A collected result is marked \`unreviewed\`; it is not automatically a verified fact.
- Preserve the original export and record the date range, geography, filters and tool used in your research notes.
- Search interest is not equivalent to purchase intent, market size or revenue.
- Public feeds and datasets may have terms of use, rate limits and attribution requirements. Respect them.
- Do not bypass logins, paywalls, CAPTCHAs, robots restrictions or access controls.
- Avoid collecting personal data. These scripts are intended for public business and market information.
- Review feed URLs before adding them. The example list is illustrative and may not be a valid feed endpoint for every publisher.
- Do not use scraped competitor prices as authoritative quotes; validate with the supplier.

## Current limitations

This is an ingestion foundation, not a complete market-intelligence crawler. It does not yet integrate authenticated APIs, Google Trends directly, PNCP/Compras.gov.br APIs, CRM systems, or automated entity resolution. Those integrations should be implemented as separate source-specific connectors with documented API terms and tests.
