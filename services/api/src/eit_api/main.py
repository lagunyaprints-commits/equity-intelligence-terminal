from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .routers.companies import router as companies_router
from .routers.ingestion import router as ingestion_router
from .routers.sources import router as sources_router
from .routers.documents import router as documents_router
from .routers.reconciliation import router as reconciliation_router

app = FastAPI(
    title="Equity Intelligence Terminal API",
    version="0.1.0",
    description="Research and analytics API for Indian listed equities.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok", "service": "eit-api"}


@app.get("/api/v1/system/info", tags=["system"])
def system_info() -> dict[str, str]:
    return {
        "name": "Equity Intelligence Terminal",
        "version": "0.1.0",
        "market": "India",
        "coverage": "NSE and BSE",
        "mode": "research-only",
        "data_status": "not-connected",
    }


app.include_router(companies_router)
app.include_router(ingestion_router)
app.include_router(sources_router)
app.include_router(documents_router)
app.include_router(reconciliation_router)
