# Equity Intelligence Terminal (EIT)

Institutional-style equity research and trading analytics for Indian listed equities across NSE and BSE.

> **Status:** Foundation setup. Market data providers are not connected yet. Do not use this application for investment decisions until data, calculations and controls have been validated.

## Planned stack
- Web: React + TypeScript + Vite
- API: Python + FastAPI + Pydantic
- Database: PostgreSQL (TimescaleDB-compatible)
- Cache and jobs: Redis
- Research: deterministic financial calculations followed by evidence-grounded AI synthesis

## Initial milestones
1. Application shell and API health checks
2. Database schema and migrations
3. NSE/BSE security master and company resolver
4. Licensed market/fundamental data adapters
5. Financial normalization, ratios and valuation
6. Source-cited research reports
7. Scanner, technical analytics and paper trading

## Data integrity
- Preserve raw provider payloads and source lineage.
- Store period, units, currency and standalone/consolidated basis.
- Track restatements rather than silently overwriting history.
- Missing data remains missing; it is never fabricated or treated as zero.
- Separate fundamental research scores from trading signals and confidence.
- No live broker order execution in the initial release.

See [docs/architecture.md](docs/architecture.md) for the initial design.
