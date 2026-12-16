from decimal import Decimal
import pytest
from eit_api.normalization import FinancialNormalizationError, normalize_basis, normalize_exchange, parse_decimal

def test_parse_decimal_preserves_precision_and_commas():
    assert parse_decimal("1,234.5600") == Decimal("1234.5600")

@pytest.mark.parametrize("value", [None, "", "   ", "not-a-number", True, "NaN", "Infinity"])
def test_parse_decimal_rejects_unsafe_values(value):
    with pytest.raises(FinancialNormalizationError):
        parse_decimal(value)

def test_exchange_and_basis_are_validated():
    assert normalize_exchange(" nse ") == "NSE"
    assert normalize_basis("Consolidated") == "consolidated"
    with pytest.raises(FinancialNormalizationError):
        normalize_exchange("NYSE")
