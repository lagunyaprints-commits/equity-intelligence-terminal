# Public Indian Equity Data Strategy

## Objective
Prefer public issuer disclosures and exchange-provided downloadable datasets for the research terminal. Paid market-data subscriptions are not assumed to be mandatory for the first research release.

## Primary sources
- SEBI Corporate Filings Directory: curated links to NSE/BSE financial results, shareholding, corporate governance, BRSR and voting disclosures.
- NSE Financial Results: quarterly and annual issuer filings, including downloadable formats where offered.
- NSE Shareholding Patterns: downloadable CSV/XBRL options where offered.
- BSE Financial Results and Shareholding Patterns: issuer filings and reporting-period disclosures.
- Issuer investor-relations websites: annual reports, investor presentations, earnings-call transcripts and official notices.
- Screener.in: analyst cross-check and manual research reference, not a bulk ingestion endpoint.

## Collection rules
A page being publicly viewable does not automatically grant rights for systematic extraction, permanent storage, or redistribution. SEBI's 2022 market-data access circular encourages free dissemination of mandated reporting/disclosure data in downloadable formats and identification of chargeable data. Source-specific terms still apply.

NSE website terms prohibit systematic or automated data collection on its website. NSE's data policy also controls use, sharing and redistribution of licensed market data. Therefore:
- Prefer official downloadable files and documented interfaces.
- Do not build a crawler against NSE pages or hidden website endpoints.
- Do not scrape Screener.in or copy its proprietary presentation/content in bulk.
- Retain source URL, original filename/document, retrieval time, filing period and checksum.
- Keep raw documents separate from normalized facts.
- Record license/terms review and permitted use for each source adapter.
- Do not republish source datasets unless the source terms permit it.

## Data confidence and reconciliation
Exchange and issuer filings are primary evidence for reported financial figures. Secondary research websites can be used as a cross-check, not as silent replacements. When sources disagree:
1. Preserve each original value and its source.
2. Prefer the latest corrected issuer filing for the reported period, while retaining the earlier filing as superseded history.
3. Mark the conflict and create a data-quality flag.
4. Never silently overwrite a conflicting figure or infer a missing value.

## First-release scope
The first release supports validated CSV imports and a source registry. The next adapter layer will process official downloaded CSV/XBRL files and issuer documents once their permitted use and formats are verified. Live quotes and tick-level feeds are separate from fundamental research data and are not required for the initial research terminal.
