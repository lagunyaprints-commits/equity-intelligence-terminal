from decimal import Decimal
from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from ..reconciliation import reconcile_facts

router = APIRouter(prefix="/api/v1/reconciliation", tags=["data quality"])


class ReconciliationRequest(BaseModel):
    facts: list[dict[str, Any]] = Field(min_length=1, max_length=10000)
    absolute_tolerance: Decimal = Decimal("0")
    relative_tolerance: Decimal = Decimal("0.0001")


@router.post("/financial-facts")
def reconcile_financial_facts(request: ReconciliationRequest) -> dict[str, Any]:
    try:
        return reconcile_facts(
            request.facts,
            absolute_tolerance=request.absolute_tolerance,
            relative_tolerance=request.relative_tolerance,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
