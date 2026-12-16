from fastapi import APIRouter
from ..source_registry import list_ingestion_sources, list_sources

router = APIRouter(prefix="/api/v1", tags=["data sources"])


@router.get("/data-sources")
def get_data_sources() -> dict[str, object]:
    return {
        "status": "source_registry",
        "automated_collection_enabled": False,
        "sources": list_sources(),
        "note": "Source-specific automation is not enabled until access and reuse terms are verified.",
    }


@router.get("/data-sources/ingestion")
def get_ingestion_sources() -> dict[str, object]:
    return {
        "status": "manual_import_ready",
        "automated_fetch_enabled": False,
        "sources": list_ingestion_sources(),
        "note": "Select a registered source_key on an authenticated CSV import. The uploaded original file is archived and its source is recorded.",
    }
