import pytest
from eit_api.ingestion import ImportValidationError, parse_company_rows, parse_financial_rows


def test_company_csv_accepts_distinct_exchange_listings():
    payload = b"name,symbol,exchange,isin\nExample Ltd,EXAMPLE,NSE,\nExample Ltd,EXAMPLE,BSE,\n"
    rows = parse_company_rows(payload)
    assert [row["exchange"] for row in rows] == ["NSE", "BSE"]


def test_company_csv_rejects_duplicate_listing():
    payload = b"name,symbol,exchange\nExample Ltd,EXAMPLE,NSE\nExample Ltd,EXAMPLE,NSE\n"
    with pytest.raises(ImportValidationError):
        parse_company_rows(payload)


def test_financial_csv_preserves_decimal_and_provenance():
    payload = b"exchange,symbol,period_end,period_type,basis,statement,line_item,value,currency,unit,source_name\nNSE,EXAMPLE,2025-06-30,quarter,consolidated,income,revenue,1234.5600,INR,absolute,provider_x\n"
    rows = parse_financial_rows(payload)
    assert str(rows[0]["value"]) == "1234.5600"
    assert rows[0]["source_name"] == "provider_x"


def test_financial_csv_rejects_missing_or_invalid_numbers():
    payload = b"exchange,symbol,period_end,period_type,basis,statement,line_item,value,currency,unit,source_name\nNSE,EXAMPLE,2025-06-30,quarter,consolidated,income,revenue,,INR,absolute,provider_x\n"
    with pytest.raises(ImportValidationError):
        parse_financial_rows(payload)
