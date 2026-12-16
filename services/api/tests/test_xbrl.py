import pytest
from eit_api.xbrl import XbrlParseError, parse_xbrl_instance

XBRL = b"""<?xml version="1.0"?>
<xbrli:xbrl xmlns:xbrli="http://www.xbrl.org/2003/instance"
 xmlns:ex="https://example.test/taxonomy" xmlns:iso4217="http://www.xbrl.org/2003/iso4217">
 <xbrli:context id="FY"><xbrli:entity><xbrli:identifier scheme="https://example.test">ABC</xbrli:identifier></xbrli:entity><xbrli:period><xbrli:startDate>2025-04-01</xbrli:startDate><xbrli:endDate>2026-03-31</xbrli:endDate></xbrli:period></xbrli:context>
 <xbrli:unit id="INR"><xbrli:measure>iso4217:INR</xbrli:measure></xbrli:unit>
 <ex:Revenue contextRef="FY" unitRef="INR" decimals="0">123456</ex:Revenue>
</xbrli:xbrl>"""


def test_xbrl_parser_extracts_context_unit_and_fact():
    result = parse_xbrl_instance(XBRL)
    assert result["fact_count"] == 1
    fact = result["facts"][0]
    assert fact["concept"] == "Revenue"
    assert fact["numeric_value"] == "123456"
    assert fact["context"]["start_date"] == "2025-04-01"
    assert fact["unit"] == "iso4217:INR"


def test_xbrl_parser_rejects_doctype():
    with pytest.raises(XbrlParseError):
        parse_xbrl_instance(b"<!DOCTYPE x [<!ENTITY e SYSTEM 'file:///etc/passwd'>]><x/>")


def test_xbrl_parser_rejects_invalid_xml():
    with pytest.raises(XbrlParseError):
        parse_xbrl_instance(b"<broken>")
