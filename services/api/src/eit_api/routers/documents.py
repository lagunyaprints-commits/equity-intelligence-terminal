import os
import secrets

from fastapi import APIRouter, Depends, Header, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..document_archive import SourceDocument, document_digest
from ..taxonomy_registry import map_concept
from ..xbrl import XbrlParseError, parse_xbrl_instance

router = APIRouter(prefix="/api/v1/admin/documents", tags=["source documents"])
MAX_UPLOAD_BYTES = 10_000_000


def require_admin_token(x_eit_admin_token: str | None = Header(default=None)) -> None:
    configured = os.getenv("EIT_ADMIN_TOKEN")
    if not configured:
        raise HTTPException(
            status_code=503,
            detail="Document archive is disabled until EIT_ADMIN_TOKEN is configured.",
        )
    if not x_eit_admin_token or not secrets.compare_digest(x_eit_admin_token, configured):
        raise HTTPException(status_code=401, detail="A valid X-EIT-Admin-Token header is required.")


@router.post("/xbrl", dependencies=[Depends(require_admin_token)])
async def archive_xbrl(
    file: UploadFile,
    source_name: str,
    source_url: str | None = None,
    filing_period: str | None = None,
    db: Session = Depends(get_db),
) -> dict[str, object]:
    payload = await file.read(MAX_UPLOAD_BYTES + 1)
    if len(payload) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="XBRL file exceeds the 10 MB limit.")
    try:
        parsed = parse_xbrl_instance(payload)
    except XbrlParseError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    digest = document_digest(payload)
    existing = db.scalar(select(SourceDocument).where(SourceDocument.sha256 == digest))
    if existing is not None:
        return {
            "status": "already_archived",
            "document_id": existing.id,
            "sha256": existing.sha256,
            "byte_size": existing.byte_size,
            "fact_count": len(existing.extracted_facts or []),
            "mapping_status": "unmapped_taxonomy_concepts",
        }

    facts = []
    for fact in parsed["facts"]:
        item = dict(fact)
        item["mapping"] = map_concept(item.get("namespace"), item["concept"])
        facts.append(item)

    document = SourceDocument(
        source_name=source_name,
        original_filename=(file.filename or "uploaded.xbrl")[:255],
        media_type=file.content_type or "application/xml",
        sha256=digest,
        byte_size=len(payload),
        document_kind="xbrl",
        filing_period=filing_period,
        source_url=source_url,
        payload=payload,
        extracted_facts=facts,
        parser_version="xbrl-parser-v1",
    )
    db.add(document)
    db.commit()
    db.refresh(document)
    return {
        "status": "archived_and_parsed",
        "document_id": document.id,
        "sha256": document.sha256,
        "byte_size": document.byte_size,
        "fact_count": len(facts),
        "context_count": parsed["context_count"],
        "unit_count": parsed["unit_count"],
        "facts": facts,
        "mapping_registry_version": "2026-12-16.1",
        "note": "Unmapped concepts remain unchanged; only explicitly reviewed registry entries are normalized.",
    }


@router.get("/{document_id}", dependencies=[Depends(require_admin_token)])
def get_archived_document(document_id: int, db: Session = Depends(get_db)) -> dict[str, object]:
    document = db.get(SourceDocument, document_id)
    if document is None:
        raise HTTPException(status_code=404, detail="Archived source document not found.")
    return {
        "document_id": document.id,
        "source_name": document.source_name,
        "original_filename": document.original_filename,
        "media_type": document.media_type,
        "sha256": document.sha256,
        "byte_size": document.byte_size,
        "document_kind": document.document_kind,
        "filing_period": document.filing_period,
        "source_url": document.source_url,
        "archived_at": document.archived_at.isoformat() if document.archived_at else None,
        "parser_version": document.parser_version,
        "facts": document.extracted_facts or [],
    }
