import pytest

from eit_api.ingestion import ImportValidationError, parse_market_price_rows


def test_market_price_csv_parses_daily_ohlcv_and_provenance():
    payload = (
        b"exchange,symbol,trade_date,open_price,high_price,low_price,close_price,volume,source_name\n"
        b"NSE,EXAMPLE,2026-12-15,100,105,99,103,125000,NSE All Reports\n"
    )
    row = parse_market_price_rows(payload)[0]
    assert row["symbol"] == "EXAMPLE"
    assert str(row["close_price"]) == "103"
    assert row["volume"] == 125000
    assert row["source_name"] == "NSE All Reports"


def test_market_price_csv_rejects_invalid_ohlc_and_duplicates():
    header = b"exchange,symbol,trade_date,high_price,low_price,close_price,source_name\n"
    invalid = header + b"NSE,EXAMPLE,2026-12-15,90,100,95,source\n"
    with pytest.raises(ImportValidationError, match="high_price"):
        parse_market_price_rows(invalid)
    duplicate = header + b"NSE,EXAMPLE,2026-12-15,105,95,100,source\nNSE,EXAMPLE,2026-12-15,106,96,101,source\n"
    with pytest.raises(ImportValidationError, match="Duplicate"):
        parse_market_price_rows(duplicate)
