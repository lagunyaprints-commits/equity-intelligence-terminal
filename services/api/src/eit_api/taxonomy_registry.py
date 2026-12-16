"""Versioned, exact-match XBRL concept mapping registry.

No default issuer mappings are shipped: mappings must be reviewed against an
issuer's taxonomy, namespace, unit and statement before being added.
"""
from typing import Any

REGISTRY_VERSION = "2026-12-16.1"
MAPPINGS: dict[tuple[str, str], dict[str, str]] = {}


def map_concept(namespace: str | None, concept: str) -> dict[str, Any]:
    if not namespace:
        return {"status": "unmapped", "registry_version": REGISTRY_VERSION}
    mapping = MAPPINGS.get((namespace, concept))
    if mapping is None:
        return {"status": "unmapped", "registry_version": REGISTRY_VERSION}
    return {
        "status": "mapped",
        "registry_version": REGISTRY_VERSION,
        "line_item": mapping["line_item"],
        "statement": mapping["statement"],
        "expected_unit": mapping.get("expected_unit"),
        "review_reference": mapping["review_reference"],
    }
