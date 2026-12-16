# Equity Intelligence Terminal (EIT)

Institutional-style equity research and trading analytics for Indian listed equities across NSE and BSE.

> **Status:** Research application foundation. Company search and imported financial-fact viewing are implemented. Market data providers are not connected; do not use this application for investment decisions until source data, calculations and controls have been validated.

## Stack
- Web: React + TypeScript + Vite
- API: Python + FastAPI + Pydantic
- Database: PostgreSQL (SQLite is available for local tests)
- Research: deterministic financial calculations followed by evidence-grounded AI synthesis (AI synthesis not yet connected)

## Run locally

### API
```bash
cd services/api
python -m venv .venv
# Activate the virtual environment, then:
pip install -e ".[dev]"
uvicorn eit_api.main:app --reload
```

### Web
```bash
cd apps/web
npm install
npm run dev
```

Set `VITE_API_BASE_URL` to the API origin when it is not `http://localhost:8000`. Configure `DATABASE_URL` and a strong `EIT_ADMIN_TOKEN` in your deployment environment. Apply SQL migrations in numeric order from `services/api/migrations/`; migrations are not run automatically.

## Implemented
- Company/security master search for NSE and BSE.
- Financial-fact CSV import with validation and source-document archiving.
- Original XBRL document archive, conservative parser, persisted extracted facts and versioned taxonomy mapping registry.
- Source registry and cross-source financial-fact reconciliation.
- Company research screen showing imported consolidated facts and data coverage.
- API tests/lint and frontend TypeScript/Vite build in GitHub Actions.

## Still required before production
- Licensed/authorized market and disclosure feeds; no automated exchange crawling is enabled.
- Verified issuer taxonomy mappings and real filing-sample validation.
- Normalized statement/ratio/valuation calculations and restatement workflow.
- Authentication/authorization for end users, production secret management, rate limits and operational monitoring.
- Database migrations applied and tested against a provisioned production database.
- Broker execution is out of scope for the initial read-only research release.

## Data integrity
- Preserve raw provider payloads and source lineage.
- Store period, units, currency and standalone/consolidated basis.
- Track restatements rather than silently overwriting history.
- Missing data remains missing; it is never fabricated or treated as zero.
- Separate fundamental research scores from trading signals and confidence.
- No live broker order execution in the initial release.

See `docs/` for architecture, data model, source strategy and ingestion procedures.
