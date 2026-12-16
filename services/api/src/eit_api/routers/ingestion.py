import os
import secrets

from fastapi import APIRouter, Depends, Header, HTTPException, Query, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..document_archive import SourceDocument, document_digest
from ..ingestion import ImportValidationError, parse_company_rows, parse_financial_rows, parse_market_price_rows, parse_nse_udiff_bhavcopy, parse_nse_security_master
from ..models import Company, FinancialPeriod, MarketPrice
from ..source_registry import get_source

router = APIRouter(prefix="/api/v1/admin/import", tags=["data ingestion"])


def _archive_csv(db: Session, file: UploadFile, payload: bytes, source_name: str, kind: str) -> int | None:
    digest = document_digest(payload)
    existing = db.scalar(
        select(SourceDocument).where(
            SourceDocument.sha256 == digest,
            SourceDocument.source_name == source_name,
        )
    )
    if existing:
        return existing.id
    document = SourceDocument(
        source_name=source_name,
        original_filename=(file.filename or f"{kind}.csv")[:255],
        media_type=file.content_type or "text/csv",
        sha256=digest,
        byte_size=len(payload),
        document_kind=kind,
        payload=payload,
    )
    db.add(document)
    db.flush()
    return document.id


def require_admin_token(x_eit_admin_token: str | None = Header(default=None)) -> None:
    configured = os.getenv("EIT_ADMIN_TOKEN")
    if not configured:
        raise HTTPException(status_code=503, detail="CSV import is disabled until EIT_ADMIN_TOKEN is configured.")
    if not x_eit_admin_token or not secrets.compare_digest(x_eit_admin_token, configured):
        raise HTTPException(status_code=401, detail="A valid X-EIT-Admin-Token header is required.")


@router.post("/companies-csv", dependencies=[Depends(require_admin_token)])
async def import_companies_csv(
    file: UploadFile,
    source_key: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> dict[str, int | str]:
    payload = await file.read(10_000_001)
    if len(payload) > 10_000_000:
        raise HTTPException(status_code=413, detail="CSV file exceeds the 10 MB limit.")
    try:
        source = get_source(source_key) if source_key else None
        source_name = source.name if source else "user_csv_import"
        rows = parse_company_rows(payload)
        if source:
            for row in rows:
                row["source_name"] = source_name
        archived_document_id = _archive_csv(db, file, payload, source_name, "company_csv")
        for row in rows:
            existing = db.scalar(select(Company).where(Company.exchange == row["exchange"], Company.symbol == row["symbol"]))
            if existing:
                for key, value in row.items():
                    setattr(existing, key, value)
            else:
                db.add(Company(**row))
        db.commit()
    except (ImportValidationError, ValueError) as exc:
        db.rollback()
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception:
        db.rollback()
        raise
    return {"status": "imported", "rows_processed": len(rows), "document_id": archived_document_id}


@router.post("/financial-facts-csv", dependencies=[Depends(require_admin_token)])
async def import_financial_facts_csv(
    file: UploadFile,
    source_key: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> dict[str, int | str]:
    payload = await file.read(10_000_001)
    if len(payload) > 10_000_000:
        raise HTTPException(status_code=413, detail="CSV file exceeds the 10 MB limit.")
    try:
        source = get_source(source_key) if source_key else None
        source_name = source.name if source else "user_csv_import"
        rows = parse_financial_rows(payload)
        if source:
            for row in rows:
                row["source_name"] = source_name
        archived_document_id = _archive_csv(db, file, payload, source_name, "financial_facts_csv")
        for row in rows:
            company = db.scalar(select(Company).where(Company.exchange == row["exchange"], Company.symbol == row["symbol"]))
            if company is None:
                raise ImportValidationError(f"Company not found: {row['exchange']}:{row['symbol']}. Import company master first.")
            values = {key: value for key, value in row.items() if key not in {"exchange", "symbol"}}
            existing = db.scalar(select(FinancialPeriod).where(
                FinancialPeriod.company_id == company.id,
                FinancialPeriod.period_end == values["period_end"],
                FinancialPeriod.period_type == values["period_type"],
                FinancialPeriod.basis == values["basis"],
                FinancialPeriod.statement == values["statement"],
                FinancialPeriod.line_item == values["line_item"],
            ))
            if existing:
                for key, value in values.items():
                    setattr(existing, key, value)
            else:
                db.add(FinancialPeriod(company_id=company.id, **values))
        db.commit()
    except (ImportValidationError, ValueError) as exc:
        db.rollback()
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception:
        db.rollback()
        raise
    return {"status": "imported", "rows_processed": len(rows), "document_id": archived_document_id}


@router.post("/market-prices-csv", dependencies=[Depends(require_admin_token)])
async def import_market_prices_csv(
    file: UploadFile,
    source_key: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> dict[str, int | str]:
    payload = await file.read(10_000_001)
    if len(payload) > 10_000_000:
        raise HTTPException(status_code=413, detail="CSV file exceeds the 10 MB limit.")
    try:
        source = get_source(source_key) if source_key else None
        source_name = source.name if source else "user_csv_import"
        rows = parse_market_price_rows(payload)
        if source:
            for row in rows:
                row["source_name"] = source_name
        archived_document_id = _archive_csv(db, file, payload, source_name, "market_prices_csv")
        for row in rows:
            company = db.scalar(select(Company).where(
                Company.exchange == row["exchange"], Company.symbol == row["symbol"]
            ))
            if company is None:
                raise ImportValidationError(
                    f"Company not found: {row['exchange']}:{row['symbol']}. Import company master first."
                )
            values = {key: value for key, value in row.items() if key not in {"exchange", "symbol"}}
            existing = db.scalar(select(MarketPrice).where(
                MarketPrice.company_id == company.id,
                MarketPrice.trade_date == values["trade_date"],
            ))
            if existing:
                for key, value in values.items():
                    setattr(existing, key, value)
            else:
                db.add(MarketPrice(company_id=company.id, **values))
        db.commit()
    except (ImportValidationError, ValueError) as exc:
        db.rollback()
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception:
        db.rollback()
        raise
    return {"status": "imported", "rows_processed": len(rows), "document_id": archived_document_id}


@router.post("/nse-udiff-bhavcopy-zip", dependencies=[Depends(require_admin_token)])
async def import_nse_udiff_bhavcopy_zip(
    file: UploadFile,
    db: Session = Depends(get_db),
) -> dict[str, object]:
    payload = await file.read(25_000_001)
    if len(payload) > 25_000_000:
        raise HTTPException(status_code=413, detail="Bhavcopy ZIP exceeds the 25 MB upload limit.")
    try:
        rows = parse_nse_udiff_bhavcopy(payload)
        if not rows:
            raise ImportValidationError("No EQ-series equity rows were found in this Bhavcopy.")
        digest = document_digest(payload)
        existing_doc = db.scalar(select(SourceDocument).where(
            SourceDocument.sha256 == digest,
            SourceDocument.source_name == "NSE CM-UDiFF Bhavcopy",
        ))
        if existing_doc:
            return {
                "status": "already_imported",
                "rows_in_file": len(rows),
                "document_id": existing_doc.id,
                "note": "This exact source file has already been archived. No duplicate import was performed.",
            }
        document = SourceDocument(
            source_name="NSE CM-UDiFF Bhavcopy",
            original_filename=(file.filename or "nse_cm_udiff_bhavcopy.zip")[:255],
            media_type=file.content_type or "application/zip",
            sha256=digest,
            byte_size=len(payload),
            document_kind="nse_cm_udiff_bhavcopy",
            payload=payload,
        )
        db.add(document)
        db.flush()
        imported = 0
        unmatched: list[str] = []
        for row in rows:
            company = db.scalar(select(Company).where(
                Company.exchange == "NSE",
                Company.symbol == row["symbol"],
            ))
            if company is None:
                unmatched.append(row["symbol"])
                continue
            values = {key: value for key, value in row.items() if key not in {"exchange", "symbol", "series"}}
            values["source_document"] = f"source_document:{document.id}"
            existing = db.scalar(select(MarketPrice).where(
                MarketPrice.company_id == company.id,
                MarketPrice.trade_date == values["trade_date"],
            ))
            if existing:
                for key, value in values.items():
                    setattr(existing, key, value)
            else:
                db.add(MarketPrice(company_id=company.id, **values))
            imported += 1
        db.commit()
    except (ImportValidationError, ValueError) as exc:
        db.rollback()
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception:
        db.rollback()
        raise
    return {
        "status": "imported",
        "rows_in_file": len(rows),
        "rows_imported": imported,
        "unmatched_symbols_count": len(unmatched),
        "unmatched_symbols_sample": sorted(set(unmatched))[:50],
        "document_id": document.id,
        "series_filter": ["EQ"],
    }


@router.post("/nse-security-master", dependencies=[Depends(require_admin_token)])
async def import_nse_security_master(
    file: UploadFile,
    db: Session = Depends(get_db),
) -> dict[str, object]:
    payload = await file.read(30_000_001)
    if len(payload) > 30_000_000:
        raise HTTPException(status_code=413, detail="NSE security master exceeds the 30 MB upload limit.")
    try:
        rows = parse_nse_security_master(payload)
        digest = document_digest(payload)
        existing_doc = db.scalar(select(SourceDocument).where(
            SourceDocument.sha256 == digest,
            SourceDocument.source_name == "NSE MII Security File",
        ))
        if existing_doc:
            return {
                "status": "already_imported",
                "rows_in_file": len(rows),
                "document_id": existing_doc.id,
            }
        document = SourceDocument(
            source_name="NSE MII Security File",
            original_filename=(file.filename or "NSE_CM_security.csv.gz")[:255],
            media_type=file.content_type or "application/gzip",
            sha256=digest,
            byte_size=len(payload),
            document_kind="nse_mii_security_master",
            payload=payload,
        )
        db.add(document)
        db.flush()
        inserted = updated = 0
        for row in rows:
            existing = db.scalar(select(Company).where(
                Company.exchange == "NSE", Company.symbol == row["symbol"]
            ))
            if existing:
                existing.name = row["name"]
                existing.isin = row["isin"]
                existing.is_active = True
                existing.source_name = row["source_name"]
                existing.source_updated_at = __import__("datetime").datetime.now(__import__("datetime").timezone.utc)
                updated += 1
            else:
                db.add(Company(**row))
                inserted += 1
        db.commit()
    except (ImportValidationError, ValueError) as exc:
        db.rollback()
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception:
        db.rollback()
        raise
    return {
        "status": "imported",
        "rows_in_file": len(rows),
        "inserted": inserted,
        "updated": updated,
        "document_id": document.id,
        "series_filter": ["EQ"],
        "note": "Listings absent from this file were not automatically deactivated.",
    }
