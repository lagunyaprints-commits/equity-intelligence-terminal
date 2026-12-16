"""Conservative parser for XBRL instance documents.

This extracts reported facts and context metadata without guessing company-specific
taxonomy mappings. Taxonomy concepts must be mapped explicitly before normalization.
"""
import xml.etree.ElementTree as ET
from datetime import date
from decimal import Decimal, InvalidOperation
from typing import Any

MAX_XBRL_BYTES = 10_000_000
XBRLI = "{http://www.xbrl.org/2003/instance}"


class XbrlParseError(ValueError):
    pass


def parse_xbrl_instance(payload: bytes) -> dict[str, Any]:
    if not payload:
        raise XbrlParseError("XBRL document is empty.")
    if len(payload) > MAX_XBRL_BYTES:
        raise XbrlParseError("XBRL document exceeds the 10 MB limit.")
    upper = payload[:100_000].upper()
    if b"<!DOCTYPE" in upper or b"<!ENTITY" in upper:
        raise XbrlParseError("DOCTYPE and ENTITY declarations are not accepted.")
    try:
        root = ET.fromstring(payload)
    except ET.ParseError as exc:
        raise XbrlParseError(f"Invalid XML/XBRL document: {exc}") from exc

    contexts: dict[str, dict[str, Any]] = {}
    units: dict[str, str] = {}
    for node in root.iter():
        if node.tag == f"{XBRLI}context":
            context_id = node.attrib.get("id")
            if not context_id:
                continue
            entity = node.find(f"{XBRLI}entity/{XBRLI}identifier")
            period = node.find(f"{XBRLI}period")
            if period is None:
                continue
            instant = period.find(f"{XBRLI}instant")
            start = period.find(f"{XBRLI}startDate")
            end = period.find(f"{XBRLI}endDate")
            contexts[context_id] = {
                "entity_scheme": entity.attrib.get("scheme") if entity is not None else None,
                "entity_identifier": entity.text if entity is not None else None,
                "instant": instant.text if instant is not None else None,
                "start_date": start.text if start is not None else None,
                "end_date": end.text if end is not None else None,
                "dimensions": [
                    {"dimension": child.attrib.get("dimension"), "member": child.attrib.get("member")}
                    for child in node.iter() if child.attrib.get("dimension")
                ],
            }
        elif node.tag == f"{XBRLI}unit":
            unit_id = node.attrib.get("id")
            if unit_id:
                measures = [m.text for m in node.iter() if m.tag.endswith("}measure") and m.text]
                units[unit_id] = "*".join(measures)

    facts = []
    for node in root:
        for fact in node.iter():
            context_ref = fact.attrib.get("contextRef")
            if not context_ref:
                continue
            raw_value = (fact.text or "").strip()
            if not raw_value:
                continue
            numeric_value = None
            try:
                numeric_value = str(Decimal(raw_value))
            except InvalidOperation:
                pass
            facts.append({
                "concept": fact.tag.split("}")[-1],
                "namespace": fact.tag[1:].split("}")[0] if fact.tag.startswith("{") else None,
                "context_ref": context_ref,
                "context": contexts.get(context_ref),
                "unit_ref": fact.attrib.get("unitRef"),
                "unit": units.get(fact.attrib.get("unitRef", "")),
                "decimals": fact.attrib.get("decimals"),
                "raw_value": raw_value,
                "numeric_value": numeric_value,
                "nil": fact.attrib.get("{http://www.w3.org/2001/XMLSchema-instance}nil") == "true",
            })
    return {
        "context_count": len(contexts),
        "unit_count": len(units),
        "fact_count": len(facts),
        "contexts": contexts,
        "units": units,
        "facts": facts,
    }
