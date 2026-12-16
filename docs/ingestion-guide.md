# Financial Data Ingestion

The ingestion endpoints accept UTF-8 CSV uploads and validate the complete file before committing database changes. A batch is capped at 10,000 non-empty rows and 10 MB.

## Security
Set a long random EIT_ADMIN_TOKEN in the API environment. Send it in the X-EIT-Admin-Token request header. Imports are disabled with HTTP 503 when the token is not configured. Never commit the token to Git or expose it in browser-side code.

## Import order
1. Apply the company/financial database migration.
2. Configure DATABASE_URL and EIT_ADMIN_TOKEN.
3. Import a provider-approved company master using templates/company_master.csv.
4. Import financial facts using templates/financial_facts.csv.

## Endpoints
- POST /api/v1/admin/import/companies-csv
- POST /api/v1/admin/import/financial-facts-csv

Use multipart/form-data with field name file. The endpoint upserts by exchange+symbol for companies and by company+period+period type+basis+statement+line item for financial facts. Financial rows must reference a company already present in the master.

## Validation
- Exchange is NSE or BSE.
- ISIN, when present, must be 12 characters.
- Financial values are parsed as fixed-precision decimals; blank values are rejected, never treated as zero.
- Period, reporting basis, statement, currency, unit and source name must be explicit.
- Errors identify the CSV row and reject the full batch. A failed batch is rolled back.

## Provider and licensing
The templates are neutral formats, not a data source. Only import data from a provider whose license permits the intended use, storage and display. Do not scrape exchange or third-party sites in violation of their terms.

## Original-file archive

Both CSV import endpoints now archive the original uploaded bytes in `source_documents`
and return a `document_id`. SHA-256 is used to reuse an existing archive record when
the exact same bytes are uploaded again. This preserves the input used for later audit
and reconciliation; it does not prove that the source itself is authoritative.

## Reconciliation

`POST /api/v1/reconciliation/financial-facts` accepts a JSON object with a `facts`
array. Each fact must include exchange, symbol, period_end, period_type, basis,
statement, line_item, currency, unit, value and source_name. Optional
`absolute_tolerance` and `relative_tolerance` fields control rounding tolerance.

The response groups comparable facts and labels each group as `single_source`,
`matched`, `matched_within_tolerance` or `conflict`. Conflicts require review.
The endpoint never overwrites financial records or chooses a preferred source.
See [source-reconciliation.md](source-reconciliation.md) for the comparison rules.


## Registered provider imports

Use `GET /api/v1/data-sources/ingestion` to retrieve the source keys accepted by the import endpoints. The catalogue currently includes NSE, BSE, SEBI, issuer filings and Screener reference entries.

For an official downloaded CSV, pass its registered source key as a query parameter:

- `POST /api/v1/admin/import/companies-csv?source_key=nse_financial_results`
- `POST /api/v1/admin/import/financial-facts-csv?source_key=nse_financial_results`

Replace the key with the actual origin of the uploaded file (for example `bse_financial_results` or `screener_reference`). The selected registered source is recorded on imported rows and in the archived original-document metadata. Do not label a file as an exchange source unless it was actually obtained from that source.

The current provider connection is an audited file-ingestion connection, not a live API feed or background crawler. Download the file from the provider's official page using an access method permitted by its terms, then upload it with the admin token. XBRL files from issuer/exchange filings can be uploaded through `POST /api/v1/admin/documents/xbrl`; the original file, extracted facts and parser version are archived.

Screener remains a manual cross-check source. Automated Screener collection is not enabled. Automated NSE/BSE retrieval is also not enabled until a permitted documented feed/API or explicit authorization is confirmed.


## Daily market prices (no API subscription required)

The API now accepts a canonical daily OHLCV CSV for end-of-day history:

- Template: `services/api/templates/market_prices.csv`
- Import: `POST /api/v1/admin/import/market-prices-csv?source_key=nse_all_reports`
- Read history: `GET /api/v1/companies/{company_id}/market-prices`
- Apply migration `0004_market_prices.sql` after migrations 0001–0003.

The importer validates dates, positive prices, OHLC relationships, non-negative volume and duplicate listing/date rows. It archives the original file and records source provenance. Import the security master first so each exchange+symbol resolves to a company.

For NSE EOD data, use the official [NSE All Reports](https://www.nseindia.in/all-reports/) catalogue. It publishes the daily UDiFF bhavcopy and security master reports. The canonical template is an intermediate format: map the downloaded report's actual headers into the template after checking its format/readme. Do not assume every exchange report has identical columns.

For financial statements, use NSE's [Integrated Filing - Financials](https://www.nseindia.in/companies-listing/corporate-integrated-filing) and [Financial Results](https://www.nseindia.com/companies-listing/corporate-filings-financial-results) pages to download the relevant CSV/XBRL filing. Upload XBRL to the document archive endpoint; upload normalized facts through the financial-facts CSV template after taxonomy review.

This release does not fetch files from NSE/BSE automatically or claim real-time prices. It provides a reproducible, auditable import path for public downloadable files. Only use downloads for which the provider terms permit the intended use.


## Direct NSE CM-UDiFF Bhavcopy ZIP import

NSE's current All Reports catalogue lists **CM-UDiFF Common Bhavcopy Final (zip)** and the matching new-format readme. The legacy CM Bhavcopy CSV is marked discontinued from 8 July 2024. Use the current UDiFF ZIP, not the discontinued legacy file.

1. Download the required date's **CM-UDiFF Common Bhavcopy Final (zip)** from the [NSE All Reports page](https://www.nseindia.in/all-reports/).
2. Ensure the local company master has NSE symbols loaded.
3. Upload the original ZIP without extracting or renaming its internal CSV:
   `POST /api/v1/admin/import/nse-udiff-bhavcopy-zip`
4. Include the `X-EIT-Admin-Token` header.
5. The API archives the original ZIP with SHA-256 provenance, parses the CSV, imports EQ-series OHLC/volume rows, and reports unmatched symbols. Re-uploading the exact same ZIP is idempotent.

The parser accepts the current UDiFF header aliases for trading symbol, series, trade date, OHLC and total trading volume. It defaults to EQ series only; BE/other series are not silently mixed into the standard equity price history. The upload is limited to 25 MB and the embedded CSV to 50 MB.

This is an end-of-day import, not a live quote connector. It does not fetch NSE files in the background. Use only the official report download and respect applicable source terms.

## NSE MII security master import

NSE All Reports publishes the **CM - MII - Security File (.gz) (NSE Listed securities)**. Download the file for the required report date from the [NSE All Reports page](https://www.nseindia.in/all-reports/). The parser uses the MII ISO-tag columns `TckrSymb`, `SctySrs`, `FinInstrmNm`, `ISIN` and, when present, `DelFlg`.

Upload the original CSV.GZ (or extracted UTF-8 CSV) to `POST /api/v1/admin/import/nse-security-master` with `X-EIT-Admin-Token`. The importer archives the original source, validates 12-character ISINs, filters to active EQ series, and upserts NSE companies by symbol. It does not automatically deactivate symbols missing from a file, because absence alone is not sufficient evidence of delisting. This import should be run before the daily NSE Bhavcopy import so symbol matching is available.


## Scheduled NSE daily sync (GitHub Actions)

The repository includes `.github/workflows/nse-daily-sync.yml`, scheduled for weekdays at 19:15 India time, plus a manual **Run workflow** action. It reads only direct report links published on NSE All Reports, downloads the latest date-stamped MII security master and CM-UDiFF Bhavcopy, and posts both original files to the authenticated EIT import endpoints. It refuses unknown hosts and does not use undocumented NSE APIs.

Before the first run, configure these repository Actions secrets under **Settings → Secrets and variables → Actions**:

- `EIT_API_BASE_URL`: HTTPS origin of the deployed EIT API, e.g. `https://api.your-domain.example` (no trailing path required).
- `EIT_ADMIN_TOKEN`: the same strong token configured as `EIT_ADMIN_TOKEN` in the API deployment.

Then run **Actions → NSE daily market data sync → Run workflow** once to verify. The scheduled job cannot write into a database until both secrets point to a reachable deployment. If NSE changes its public page layout or stops publishing direct links, the job fails visibly rather than switching to undocumented endpoints. This workflow handles end-of-day data, not live intraday quotes.
