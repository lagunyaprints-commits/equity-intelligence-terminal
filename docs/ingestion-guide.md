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
