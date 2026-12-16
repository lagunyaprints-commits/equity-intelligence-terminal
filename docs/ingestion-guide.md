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
