-- Daily end-of-day OHLCV archive for permitted downloadable market reports.
CREATE TABLE IF NOT EXISTS market_prices (
 id BIGSERIAL PRIMARY KEY,
 company_id BIGINT NOT NULL REFERENCES companies(id) ON DELETE CASCADE,
 trade_date DATE NOT NULL,
 open_price NUMERIC(18,4), high_price NUMERIC(18,4), low_price NUMERIC(18,4),
 close_price NUMERIC(18,4) NOT NULL CHECK (close_price > 0),
 volume BIGINT CHECK (volume IS NULL OR volume >= 0),
 source_name VARCHAR(120) NOT NULL, source_document VARCHAR(500),
 retrieved_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
 CONSTRAINT uq_market_price_company_date UNIQUE(company_id, trade_date)
);
CREATE INDEX IF NOT EXISTS ix_market_prices_company_date ON market_prices(company_id, trade_date DESC);
