CREATE TABLE IF NOT EXISTS source_documents (
    id BIGSERIAL PRIMARY KEY,
    source_name VARCHAR(120) NOT NULL,
    original_filename VARCHAR(255) NOT NULL,
    media_type VARCHAR(120) NOT NULL,
    sha256 VARCHAR(64) NOT NULL,
    byte_size BIGINT NOT NULL,
    document_kind VARCHAR(32) NOT NULL,
    filing_period VARCHAR(32),
    source_url VARCHAR(1000),
    payload BYTEA NOT NULL,
    archived_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_source_documents_sha256 ON source_documents(sha256);
