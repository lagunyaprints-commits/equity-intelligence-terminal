-- PostgreSQL migration: company master and normalized financial facts.
-- Apply with a migration runner; the API does not auto-execute this file.
CREATE TABLE IF NOT EXISTS companies (
 id BIGSERIAL PRIMARY KEY, name VARCHAR(240) NOT NULL, symbol VARCHAR(40) NOT NULL,
 exchange VARCHAR(8) NOT NULL CHECK (exchange IN ('NSE','BSE')), isin VARCHAR(12) UNIQUE,
 sector VARCHAR(120), industry VARCHAR(160), is_active BOOLEAN NOT NULL DEFAULT TRUE,
 source_name VARCHAR(120), source_updated_at TIMESTAMPTZ,
 created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(), updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
 CONSTRAINT uq_company_exchange_symbol UNIQUE(exchange,symbol)
);
CREATE INDEX IF NOT EXISTS ix_companies_name ON companies(name);
CREATE TABLE IF NOT EXISTS financial_periods (
 id BIGSERIAL PRIMARY KEY, company_id BIGINT NOT NULL REFERENCES companies(id) ON DELETE CASCADE,
 period_start DATE, period_end DATE NOT NULL,
 period_type VARCHAR(16) NOT NULL CHECK (period_type IN ('quarter','half-year','annual','ttm')),
 basis VARCHAR(16) NOT NULL CHECK (basis IN ('standalone','consolidated')),
 statement VARCHAR(24) NOT NULL CHECK (statement IN ('income','balance_sheet','cash_flow','ratio')),
 line_item VARCHAR(120) NOT NULL, value NUMERIC(24,6) NOT NULL,
 currency VARCHAR(3) NOT NULL DEFAULT 'INR', unit VARCHAR(24) NOT NULL DEFAULT 'absolute',
 source_name VARCHAR(120) NOT NULL, source_document VARCHAR(500),
 retrieved_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
 CONSTRAINT uq_financial_fact_period_basis_line UNIQUE(company_id,period_end,period_type,basis,statement,line_item)
);
CREATE INDEX IF NOT EXISTS ix_financial_period_company_end ON financial_periods(company_id,period_end DESC);
