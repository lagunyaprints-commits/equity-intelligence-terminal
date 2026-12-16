"""Source-to-source reconciliation for normalized financial facts.

This module never selects a winning source. It groups comparable facts and flags
disagreements so a reviewer can resolve them without silent overwrites.
"""
from decimal import Decimal, InvalidOperation
from typing import Any

FACT_KEY_FIELDS = (
    "exchange",
    "symbol",
    "period_end",
    "period_type",
    "basis",
    "statement",
    "line_item",
    "currency",
    "unit",
)


def _key(fact: dict[str, Any]) -> tuple[str, ...]:
    missing = [field for field in FACT_KEY_FIELDS if fact.get(field) in (None, "")]
    if missing:
        raise ValueError("Missing reconciliation key fields: " + ", ".join(missing))
    return tuple(str(fact[field]).strip().upper() for field in FACT_KEY_FIELDS)


def _decimal(value: Any) -> Decimal:
    try:
        return Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValueError(f"Invalid financial value: {value!r}") from exc


def reconcile_facts(
    facts: list[dict[str, Any]], *, absolute_tolerance: Decimal = Decimal("0"),
    relative_tolerance: Decimal = Decimal("0.0001"),
) -> dict[str, Any]:
    """Group facts by identity and flag material cross-source value differences."""
    if absolute_tolerance < 0 or relative_tolerance < 0:
        raise ValueError("Tolerances cannot be negative.")

    groups: dict[tuple[str, ...], list[dict[str, Any]]] = {}
    for fact in facts:
        groups.setdefault(_key(fact), []).append(fact)

    results = []
    for key, candidates in groups.items():
        sources = [str(item.get("source_name") or "unknown") for item in candidates]
        values = [_decimal(item["value"]) for item in candidates]
        unique_values = set(values)
        if len(candidates) == 1:
            status = "single_source"
        elif len(unique_values) == 1:
            status = "matched"
        else:
            low, high = min(values), max(values)
            scale = max(abs(low), abs(high), Decimal("1"))
            difference = high - low
            status = (
                "matched_within_tolerance"
                if difference <= absolute_tolerance or difference / scale <= relative_tolerance
                else "conflict"
            )
        results.append({
            "key": dict(zip(FACT_KEY_FIELDS, key, strict=True)),
            "status": status,
            "candidate_count": len(candidates),
            "sources": sources,
            "values": [str(value) for value in values],
            "requires_review": status == "conflict",
        })

    counts: dict[str, int] = {}
    for result in results:
        counts[result["status"]] = counts.get(result["status"], 0) + 1
    return {"group_count": len(results), "status_counts": counts, "groups": results}
