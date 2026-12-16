-- Persist parsed XBRL facts separately from the original immutable source payload.
ALTER TABLE source_documents ADD COLUMN IF NOT EXISTS extracted_facts JSONB;
ALTER TABLE source_documents ADD COLUMN IF NOT EXISTS parser_version VARCHAR(32);
