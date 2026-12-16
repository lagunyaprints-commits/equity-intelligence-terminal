from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_, select
from sqlalchemy.orm import Session
from ..analytics import calculate_period_metrics, group_statement_facts
from ..database import get_db
from ..models import Company, FinancialPeriod, MarketPrice
from ..schemas import CompanyRead, DataCoverageRead, FinancialFactRead

router = APIRouter(prefix="/api/v1", tags=["company research"])

@router.get("/companies", response_model=list[CompanyRead])
def search_companies(q: str = Query(min_length=1, max_length=120), exchange: str | None = Query(default=None, pattern="^(NSE|BSE)$"), limit: int = Query(default=20, ge=1, le=100), db: Session = Depends(get_db)) -> list[Company]:
    term = f"%{q.strip()}%"
    stmt = select(Company).where(Company.is_active.is_(True), or_(Company.name.ilike(term), Company.symbol.ilike(term), Company.isin == q.strip().upper()))
    if exchange:
        stmt = stmt.where(Company.exchange == exchange)
    return list(db.scalars(stmt.order_by(Company.name).limit(limit)).all())

@router.get("/companies/{exchange}/{symbol}", response_model=CompanyRead)
def get_company(exchange: str, symbol: str, db: Session = Depends(get_db)) -> Company:
    exchange = exchange.upper()
    if exchange not in {"NSE", "BSE"}:
        raise HTTPException(status_code=422, detail="Exchange must be NSE or BSE.")
    company = db.scalar(select(Company).where(Company.exchange == exchange, Company.symbol == symbol.upper(), Company.is_active.is_(True)))
    if company is None:
        raise HTTPException(status_code=404, detail="Company not found in the local security master.")
    return company

@router.get("/companies/{company_id}/financials", response_model=list[FinancialFactRead])
def get_company_financials(company_id: int, basis: str = Query(default="consolidated", pattern="^(standalone|consolidated)$"), db: Session = Depends(get_db)) -> list[FinancialPeriod]:
    if db.get(Company, company_id) is None:
        raise HTTPException(status_code=404, detail="Company not found.")
    stmt = select(FinancialPeriod).where(FinancialPeriod.company_id == company_id, FinancialPeriod.basis == basis).order_by(FinancialPeriod.period_end.desc(), FinancialPeriod.statement, FinancialPeriod.line_item)
    return list(db.scalars(stmt).all())

@router.get("/companies/{company_id}/financial-statements")
def get_financial_statements(
    company_id: int,
    basis: str = Query(default="consolidated", pattern="^(standalone|consolidated)$"),
    period_type: str | None = Query(default=None, pattern="^(quarter|half-year|annual|ttm)$"),
    db: Session = Depends(get_db),
) -> list[dict]:
    if db.get(Company, company_id) is None:
        raise HTTPException(status_code=404, detail="Company not found.")
    stmt = select(FinancialPeriod).where(FinancialPeriod.company_id == company_id, FinancialPeriod.basis == basis)
    if period_type:
        stmt = stmt.where(FinancialPeriod.period_type == period_type)
    rows = list(db.scalars(stmt.order_by(FinancialPeriod.period_end.desc())).all())
    return group_statement_facts(rows)

@router.get("/companies/{company_id}/financial-metrics")
def get_financial_metrics(
    company_id: int,
    basis: str = Query(default="consolidated", pattern="^(standalone|consolidated)$"),
    db: Session = Depends(get_db),
) -> list[dict]:
    if db.get(Company, company_id) is None:
        raise HTTPException(status_code=404, detail="Company not found.")
    rows = list(db.scalars(select(FinancialPeriod).where(
        FinancialPeriod.company_id == company_id,
        FinancialPeriod.basis == basis,
    ).order_by(FinancialPeriod.period_end.desc())).all())
    grouped: dict[tuple, list[FinancialPeriod]] = {}
    for row in rows:
        key = (row.period_end, row.period_type, row.basis, row.currency)
        grouped.setdefault(key, []).append(row)
    return [{
        "period_end": key[0], "period_type": key[1], "basis": key[2], "currency": key[3],
        "metrics": calculate_period_metrics(group),
        "methodology": "Only exact canonical line_item keys are used; null means missing or undefined.",
        "source_names": sorted({item.source_name for item in group}),
    } for key, group in sorted(grouped.items(), key=lambda item: item[0][0], reverse=True)]

@router.get("/companies/{company_id}/data-coverage", response_model=DataCoverageRead)
def get_company_coverage(company_id: int, db: Session = Depends(get_db)) -> DataCoverageRead:
    company = db.get(Company, company_id)
    if company is None:
        raise HTTPException(status_code=404, detail="Company not found.")
    count = len(company.financial_periods)
    return DataCoverageRead(company_id=company_id, financial_fact_count=count, data_status="available" if count else "not-connected", note="Stored fact count does not imply completeness or freshness.")


@router.get("/companies/{company_id}/market-prices")
def get_company_market_prices(
    company_id: int,
    start_date: str | None = Query(default=None),
    end_date: str | None = Query(default=None),
    limit: int = Query(default=250, ge=1, le=2000),
    db: Session = Depends(get_db),
) -> list[dict]:
    from datetime import date

    if db.get(Company, company_id) is None:
        raise HTTPException(status_code=404, detail="Company not found.")
    stmt = select(MarketPrice).where(MarketPrice.company_id == company_id)
    try:
        if start_date:
            stmt = stmt.where(MarketPrice.trade_date >= date.fromisoformat(start_date))
        if end_date:
            stmt = stmt.where(MarketPrice.trade_date <= date.fromisoformat(end_date))
    except ValueError as exc:
        raise HTTPException(status_code=422, detail="Dates must use YYYY-MM-DD format.") from exc
    rows = list(db.scalars(stmt.order_by(MarketPrice.trade_date.desc()).limit(limit)).all())
    return [{
        "trade_date": row.trade_date,
        "open": row.open_price,
        "high": row.high_price,
        "low": row.low_price,
        "close": row.close_price,
        "volume": row.volume,
        "source_name": row.source_name,
        "source_document": row.source_document,
        "retrieved_at": row.retrieved_at,
    } for row in rows]
