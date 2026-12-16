from datetime import date
from decimal import Decimal
from types import SimpleNamespace

from eit_api.analytics import calculate_period_metrics, group_statement_facts


def fact(statement, line_item, value, **kwargs):
    return SimpleNamespace(
        statement=statement, line_item=line_item, value=Decimal(str(value)),
        period_start=None, period_end=date(2026, 3, 31), period_type="annual",
        basis="consolidated", currency="INR", unit="absolute",
        source_name="issuer filing", source_document="filing-1", retrieved_at=None,
        **kwargs,
    )


def test_calculates_only_canonical_ratios():
    rows = [
        fact("income", "revenue", "1000"),
        fact("income", "gross_profit", "400"),
        fact("income", "operating_profit", "150"),
        fact("income", "net_profit", "100"),
        fact("balance_sheet", "current_assets", "500"),
        fact("balance_sheet", "current_liabilities", "250"),
        fact("balance_sheet", "total_debt", "200"),
        fact("balance_sheet", "total_equity", "400"),
        fact("cash_flow", "cash_from_operations", "120"),
        fact("income", "revenue_as_reported", "900"),
    ]
    result = calculate_period_metrics(rows)
    assert result["gross_margin"] == Decimal("0.4")
    assert result["operating_margin"] == Decimal("0.15")
    assert result["net_margin"] == Decimal("0.1")
    assert result["current_ratio"] == Decimal("2")
    assert result["debt_to_equity"] == Decimal("0.5")
    assert result["operating_cash_flow_to_net_profit"] == Decimal("1.2")


def test_missing_or_zero_denominators_return_none():
    assert calculate_period_metrics([fact("income", "revenue", "0")])["net_margin"] is None
    assert calculate_period_metrics([])["current_ratio"] is None


def test_groups_facts_and_keeps_source_provenance():
    groups = group_statement_facts([
        fact("income", "revenue", "100"),
        fact("income", "net_profit", "10"),
    ])
    assert len(groups) == 1
    assert groups[0]["statement"] == "income"
    assert groups[0]["currency"] == "INR"
    assert groups[0]["facts"][0]["source_name"] == "issuer filing"
