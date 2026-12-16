from fastapi import APIRouter
from ..source_registry import list_sources

router = APIRouter(prefix="/api/v1", tags=["data sources"])


@router.get("/data-sources")
def get_data_sources() -> dict[str, object]:
    return {
        "status": "source_registry",
        "automated_collection_enabled": False,
        "sources": list_sources(),
        "note": "Registry entries are research references. Automated ingestion is enabled only for permitted downloadable files or authorized interfaces.",
    }
