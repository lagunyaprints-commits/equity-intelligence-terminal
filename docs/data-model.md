# Phase 2 — Company Master & Financial Data Engine

## Company master
A company is identified by exchange and trading symbol. ISIN is a cross-market identifier when supplied by an authoritative source. NSE and BSE listings remain separate security-master records and may refer to the same issuer; do not merge them solely by name.

## Financial facts
Each normalized fact retains company, reporting period, period type, reporting basis, statement, line-item key, numeric value, currency, unit/scale, source name, source document and retrieval timestamp.

Values use fixed-precision decimals. Missing values are not zero. Currency and scale must be supplied by a source adapter; the normalizer does not infer them.

## API
- GET /api/v1/companies?q=...&exchange=NSE
- GET /api/v1/companies/{exchange}/{symbol}
- GET /api/v1/companies/{company_id}/financials?basis=consolidated
- GET /api/v1/companies/{company_id}/data-coverage

## Provider integration boundary
No market-data or fundamentals vendor is configured in this phase. The database schema and read APIs are provider-neutral. Before loading production data, select a licensed provider and document exchange coverage, historical depth, update frequency, permitted storage/display and redistribution terms.

## Operational notes
- Configure DATABASE_URL for PostgreSQL in deployed environments.
- The local default SQLite database is for development only.
- Apply migrations/0001_company_financial_master.sql to PostgreSQL before starting the API.
- ORM metadata is not automatically created at startup.
- Current endpoints are read-only; ingestion and admin authentication are separate follow-up work.
