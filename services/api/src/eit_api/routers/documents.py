import os
import secrets

from fastapi import APIRouter, Depends, Header, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..document_archive import SourceDocument, document_digest
from ..xbrl import XbrlParseError, parse_xbrl_instance

router = APIRouter(prefix="/api/v1/admin/documents", tags=["source documents"])
MAX_UPLOAD_BYTES = 10_000_000


def require_admin_token(x_eit_admin_token: str | None = Header(default=None)) -> None:
    configured = os.getenv("EIT_ADMIN_TOKEN")
    if not configured:
        raise HTTPException(status_code=503, detail="Document archive is disabled until EIT_ADMIN_TOKEN is configured.")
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
    )
    db.add(document)
    db.commit()
    db.refresh(document)
    return {
        "status": "archived_and_parsed",
        "document_id": document.id,
        "sha256": document.sha256,
        "byte_size": document.byte_size,
        "fact_count": parsed["fact_count"],
        "context_count": parsed["context_count"],
        "unit_count": parsed["unit_count"],
        "facts": parsed["facts"],
        "mapping_status": "unmapped_taxonomy_concepts",
        "note": "Facts are preserved with original taxonomy concepts. No financial line-item mapping has been assumed.",
    }
