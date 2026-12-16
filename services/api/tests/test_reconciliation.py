from eit_api.reconciliation import reconcile_facts


def fact(value: str, source: str) -> dict[str, str]:
    return {
        "exchange": "NSE",
        "symbol": "ABC",
        "period_end": "2026-03-31",
        "period_type": "annual",
        "basis": "consolidated",
        "statement": "income",
        "line_item": "revenue",
        "currency": "INR",
        "unit": "absolute",
        "value": value,
        "source_name": source,
    }


def test_identical_source_facts_match():
    result = reconcile_facts([fact("100", "exchange_a"), fact("100", "issuer")])
    assert result["status_counts"] == {"matched": 1}
    assert result["groups"][0]["requires_review"] is False


def test_material_difference_is_flagged_without_selecting_winner():
    result = reconcile_facts([fact("100", "exchange_a"), fact("125", "issuer")])
    group = result["groups"][0]
    assert group["status"] == "conflict"
    assert group["requires_review"] is True
    assert group["values"] == ["100", "125"]


def test_single_source_is_not_misreported_as_reconciled():
    result = reconcile_facts([fact("100", "issuer")])
    assert result["groups"][0]["status"] == "single_source"


def test_small_rounding_difference_can_be_tolerated():
    result = reconcile_facts([fact("100", "exchange_a"), fact("100.001", "issuer")])
    assert result["groups"][0]["status"] == "matched_within_tolerance"
