from decimal import Decimal, InvalidOperation
from typing import Any

class FinancialNormalizationError(ValueError):
    """Raised when a provider value cannot be safely normalized."""

def parse_decimal(value: Any) -> Decimal:
    """Parse a provider number without guessing units or treating blanks as zero."""
    if value is None or (isinstance(value, str) and not value.strip()):
        raise FinancialNormalizationError("Missing financial value; blank is not zero.")
    if isinstance(value, bool):
        raise FinancialNormalizationError("Boolean values are not valid financial facts.")
    try:
        parsed = Decimal(str(value).replace(",", "").strip())
    except (InvalidOperation, AttributeError) as exc:
        raise FinancialNormalizationError(f"Invalid numeric value: {value!r}") from exc
    if not parsed.is_finite():
        raise FinancialNormalizationError("Financial values must be finite.")
    return parsed

def normalize_exchange(value: str) -> str:
    exchange = value.strip().upper()
    if exchange not in {"NSE", "BSE"}:
        raise FinancialNormalizationError("Exchange must be NSE or BSE.")
    return exchange

def normalize_basis(value: str) -> str:
    basis = value.strip().lower()
    if basis not in {"standalone", "consolidated"}:
        raise FinancialNormalizationError("Basis must be standalone or consolidated.")
    return basis
