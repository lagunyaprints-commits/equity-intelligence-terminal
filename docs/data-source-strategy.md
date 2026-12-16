# Public Indian Equity Data Strategy

## Objective

Build the broadest practical NSE/BSE equity research dataset using exchange disclosures, issuer publications, Screener.in and other reputable open/public sources. Prefer automated ingestion where a source provides an authorized API, feed or downloadable dataset whose terms permit the intended use. Use a controlled manual-upload path where automation or storage rights are unclear.

Paid market-data subscriptions are not assumed for the first fundamental-research release. Public visibility is not treated as blanket permission to scrape, store or redistribute.

## Source hierarchy

### Tier 1 — primary evidence

- NSE issuer filings: quarterly/annual financial results, shareholding patterns, corporate announcements, corporate actions and other mandated disclosures.
- BSE issuer filings: financial results, shareholding patterns, announcements and corporate disclosures.
- SEBI Corporate Filings Directory and SEBI publications: discovery and reference for mandated disclosures and regulatory material.
- Issuer investor-relations websites: annual reports, investor presentations, results, earnings-call transcripts/webcasts and official notices.

These sources establish reported company facts. Preserve the original filing and its metadata.

### Tier 2 — secondary research and cross-checks

- Screener.in: financial history, ratios, peer comparison and company research cross-checks, subject to its access and reuse terms. Do not bulk scrape or copy its proprietary presentation/content without permission.
- Other reputable public financial-data platforms: use only after recording the provider, exact dataset, source URL, update cadence, permitted collection method and storage/redistribution terms.

Secondary sources must not silently replace issuer-reported values. Differences should be retained as reconciliation conflicts.

### Tier 3 — macroeconomic and contextual datasets

Evaluate official public datasets from RBI, Ministry of Statistics and Programme Implementation (MoSPI), data.gov.in and other relevant government/regulatory sources for interest rates, inflation, GDP, sector and economic context. Add a connector only after verifying dataset availability, attribution requirements, API/download limits and reuse terms.

## Coverage target

The source catalogue and ingestion roadmap should cover:

| Data domain | Preferred evidence |
|---|---|
| Company/security master, symbol, ISIN, exchange listing | NSE/BSE security files and issuer/exchange records |
| Quarterly and annual financial statements | NSE/BSE filings, issuer XBRL/PDF/CSV, annual reports |
| Key ratios and historical financial summaries | Calculated from normalized issuer facts; Screener as a cross-check |
| Shareholding and promoter holding | NSE/BSE quarterly shareholding disclosures |
| Corporate announcements and actions | NSE/BSE disclosures and issuer notices |
| Annual reports and investor presentations | Issuer investor-relations websites and exchange attachments |
| Earnings calls and management commentary | Issuer-published transcripts, presentations and webcasts |
| Governance, related-party and auditor information | Exchange/SEBI disclosures and annual reports |
| Industry and macro context | Official government datasets and reputable open sources |
| Prices, volume and market depth | Authorized exchange/provider feeds or permitted downloadable datasets; not assumed to be free/live |

## Collection and adapter rules

1. Maintain a source registry for every provider and dataset, including URL, domain, collection mode, terms-review status, attribution, update cadence and last successful retrieval.
2. Prefer documented APIs, official bulk downloads, downloadable CSV/XBRL and issuer-published documents where the source terms allow the intended use.
3. NSE website terms restrict systematic or automated collection. Do not build a crawler against NSE pages or hidden website endpoints. Use permitted downloads, documented interfaces or written permission.
4. Apply the same terms review to BSE, Screener and every other provider; do not assume that an accessible page or downloadable file permits bulk collection or permanent storage.
5. Screener is a secondary cross-check by default, not a bulk-ingestion endpoint. Upgrade its integration mode only if a permitted API/feed or written authorization is confirmed.
6. Keep manual upload available for source documents that cannot currently be collected automatically.
7. Store original payload/document, checksum, source URL, retrieval timestamp, filing date, reporting period, parser version and license/terms review reference.
8. Separate raw documents, extracted facts, normalized facts and calculated metrics. Every normalized value must retain source lineage.
9. Add retries, rate limits, backoff, idempotency, duplicate detection, parser validation and ingestion audit logs to automated adapters.
10. Do not redistribute source datasets unless the applicable terms permit it.

## Reconciliation and data quality

- Treat exchange and issuer filings as primary evidence for reported company figures.
- Keep source values side by side when they disagree; never silently overwrite a value.
- Prefer a later corrected issuer filing for the same period only when the filing clearly supersedes the earlier one. Preserve both versions and their status.
- Record standalone/consolidated basis, period start/end, period type, currency, unit, accounting concept and restatement status.
- Do not combine facts across incompatible periods, bases, currencies or units.
- Missing values remain missing; they are never fabricated or treated as zero.
- Distinguish reported values, provider-derived values, calculated metrics and analyst estimates.

## Implementation status

The current application has a source registry, CSV/XBRL manual ingestion, original-document archiving, a conservative XBRL parser, a versioned taxonomy mapping framework, reconciliation and normalized financial metrics.

The next integration work is to add source-specific adapters in this order:

1. Official NSE/BSE issuer-disclosure downloads and XBRL/CSV files, using only permitted collection paths.
2. Issuer investor-relations document ingestion.
3. Approved open government/regulatory datasets for macro and sector context.
4. Screener or other secondary-provider integration only where the relevant terms or authorization permit it.

No live quote feed, exchange crawler, hidden endpoint, or bulk Screener scraper is enabled by this strategy. Market prices and tick-level data require a separately approved provider/access method.
