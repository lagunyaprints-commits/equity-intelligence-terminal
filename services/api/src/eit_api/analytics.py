from collections import defaultdict
from decimal import Decimal
from typing import Any

# Only these canonical identifiers are eligible for automatic ratio calculations.
# Provider-specific taxonomy concepts must be reviewed and mapped to these keys first.
RATIO_INPUTS = {
    "revenue": ("income", "revenue"),
    "gross_profit": ("income", "gross_profit"),
    "operating_profit": ("income", "operating_profit"),
    "net_profit": ("income", "net_profit"),
    "current_assets": ("balance_sheet", "current_assets"),
    "current_liabilities": ("balance_sheet", "current_liabilities"),
    "total_debt": ("balance_sheet", "total_debt"),
    "total_equity": ("balance_sheet", "total_equity"),
    "cash_from_operations": ("cash_flow", "cash_from_operations"),
}

def _safe_ratio(numerator: Decimal | None, denominator: Decimal | None) -> Decimal | None:
    if numerator is None or denominator is None or denominator == 0:
        return None
    return numerator / denominator

def calculate_period_metrics(facts: list[Any]) -> dict[str, Decimal | None]:
    """Calculate ratios only from exact canonical line-item identifiers."""
    values: dict[str, Decimal] = {}
    for fact in facts:
        key = str(fact.line_item).strip().lower()
        expected = RATIO_INPUTS.get(key)
        if expected and (fact.statement, key) == expected:
            values[key] = Decimal(str(fact.value))

    revenue = values.get("revenue")
    net_profit = values.get("net_profit")
    return {
        "gross_margin": _safe_ratio(values.get("gross_profit"), revenue),
        "operating_margin": _safe_ratio(values.get("operating_profit"), revenue),
        "net_margin": _safe_ratio(net_profit, revenue),
        "current_ratio": _safe_ratio(values.get("current_assets"), values.get("current_liabilities")),
        "debt_to_equity": _safe_ratio(values.get("total_debt"), values.get("total_equity")),
        "operating_cash_flow_to_net_profit": _safe_ratio(values.get("cash_from_operations"), net_profit),
    }

def group_statement_facts(facts: list[Any]) -> list[dict[str, Any]]:
    """Group already-normalized facts without inferring missing values or units."""
    grouped: dict[tuple[Any, ...], list[Any]] = defaultdict(list)
    for fact in facts:
        key = (fact.period_start, fact.period_end, fact.period_type, fact.basis,
               fact.statement, fact.currency, fact.unit)
        grouped[key].append(fact)
    output = []
    for key, rows in sorted(grouped.items(), key=lambda item: (item[0][1], item[0][4]), reverse=True):
        period_start, period_end, period_type, basis, statement, currency, unit = key
        output.append({
            "period_start": period_start,
            "period_end": period_end,
            "period_type": period_type,
            "basis": basis,
            "statement": statement,
            "currency": currency,
            "unit": unit,
            "facts": [{
                "line_item": row.line_item,
                "value": row.value,
                "source_name": row.source_name,
                "source_document": row.source_document,
                "retrieved_at": row.retrieved_at,
            } for row in sorted(rows, key=lambda row: row.line_item)],
        })
    return output
