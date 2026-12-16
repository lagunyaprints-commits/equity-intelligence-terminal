# XBRL Document Archive and Parser

## Endpoints
- `POST /api/v1/admin/documents/xbrl`: archive and parse an XBRL instance.
- `GET /api/v1/admin/documents/{document_id}`: retrieve archived metadata and persisted extracted facts.

Multipart form fields for upload:
- `file`: XBRL instance XML
- `source_name`: source or exchange/issuer name
- `source_url`: original disclosure URL (optional)
- `filing_period`: reporting period label (optional)

Authentication: `X-EIT-Admin-Token`. Configure `EIT_ADMIN_TOKEN` server-side.
The endpoint is disabled if the token is absent.

## Processing
1. Enforce a 10 MB upload limit.
2. Reject XML documents containing DOCTYPE or ENTITY declarations.
3. Parse XBRL contexts, entity identifiers, reporting periods, dimensions, units and facts.
4. Preserve original uploaded bytes, SHA-256, parser version and extracted facts.
5. Re-uploading identical bytes returns the existing archive record rather than storing a duplicate.
6. Expose persisted facts through the authenticated document retrieval endpoint.

## Mapping policy
The versioned registry is in `eit_api/taxonomy_registry.py`. It uses exact namespace + concept
matches and currently ships with no issuer-specific mappings. A mapping must be reviewed
against the issuer taxonomy, statement and unit before being added. Unknown concepts remain
unmapped; no line item or value is guessed. The registry version is returned with extracted facts.

## Database
Apply migrations in order: 0001 company/financial master, 0002 source document archive,
then 0003 extracted XBRL facts. The API does not auto-execute migrations. The archive currently
stores payload bytes in PostgreSQL BYTEA and extracted facts in JSONB. For production-scale
archives, migrate payloads to object storage and keep metadata/checksum in PostgreSQL.
