# XBRL Document Archive and Parser

## Endpoint
POST /api/v1/admin/documents/xbrl

Multipart form fields:
- file: XBRL instance XML
- source_name: source or exchange/issuer name
- source_url: original disclosure URL (optional)
- filing_period: reporting period label (optional)

Authentication: X-EIT-Admin-Token. Configure EIT_ADMIN_TOKEN server-side. The endpoint is disabled if the token is absent.

## Processing
1. Enforce a 10 MB upload limit.
2. Reject XML documents containing DOCTYPE or ENTITY declarations.
3. Parse XBRL contexts, entity identifiers, reporting periods, dimensions, units and facts.
4. Preserve the original uploaded bytes in the source_documents archive.
5. Calculate SHA-256 to support duplicate detection and provenance checks.
6. Return extracted facts for review.

## Mapping policy
This phase deliberately does not convert arbitrary taxonomy concepts into normalized financial line items. A taxonomy mapping registry must be versioned and reviewed for each issuer taxonomy/extension. Facts with unknown concepts remain archived and visible as unmapped; no values are guessed.

## Database
Apply migrations/0002_source_document_archive.sql after migration 0001. The archive currently stores payload bytes in PostgreSQL BYTEA. For production-scale archives, migrate payloads to object storage and keep metadata/checksum in PostgreSQL.
