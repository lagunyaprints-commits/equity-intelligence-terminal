# Initial Architecture

## Product boundary
EIT is a research and analytics workspace for Indian equities listed on NSE and BSE. The first release is read-only: no live broker order execution. Paper trading may be added after the research and data foundations are validated.

## Services
- `apps/web`: React + TypeScript + Vite user interface.
- `services/api`: Python + FastAPI application API.
- PostgreSQL: normalized company, security, financial, event and research records.
- Redis: caching and background-job coordination (planned).
- Object storage: provider payloads and source documents (planned).

## Core research pipeline
1. Resolve company, exchange and security identifiers.
2. Retrieve licensed source data and preserve raw payloads.
3. Normalize financial periods, units, currencies and reporting basis.
4. Calculate ratios and valuation metrics deterministically.
5. Run data-quality and forensic checks.
6. Generate source-cited research synthesis.
7. Store report, score, confidence and lineage separately.

## Planned domains
- Company/security master
- Quotes and historical prices
- Financial statements and ratios
- Shareholding and promoter events
- Corporate announcements and documents
- Concall transcripts and management claims
- Industry and competitor research
- Valuation, quality and risk flags
- Technical indicators, scanners and paper trading
- Watchlists, alerts, exports and audit logs

## Data integrity rules
- Every fact should retain source, retrieval time and lineage.
- Store currency, scale/unit, period, and standalone/consolidated basis.
- Preserve restatements and corrections.
- Never invent missing values or silently convert missing data to zero.
- Distinguish score, confidence, coverage and data freshness.
- Respect provider licensing, exchange terms and storage/display rights.

## API foundation
- `GET /health`
- `GET /api/v1/system/info`

Further API groups will be introduced only with validated schemas and source adapters.
