from datetime import date, datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field

class CompanyRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    symbol: str
    exchange: str
    isin: str | None = None
    sector: str | None = None
    industry: str | None = None
    is_active: bool
    source_name: str | None = None
    source_updated_at: datetime | None = None

class FinancialFactRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    period_start: date | None = None
    period_end: date
    period_type: str
    basis: str
    statement: str
    line_item: str
    value: Decimal
    currency: str
    unit: str
    source_name: str
    source_document: str | None = None
    retrieved_at: datetime | None = None

class DataCoverageRead(BaseModel):
    company_id: int
    financial_fact_count: int = Field(ge=0)
    data_status: str
    note: str
