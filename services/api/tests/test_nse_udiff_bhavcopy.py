import io
import zipfile

import pytest

from eit_api.ingestion import ImportValidationError, parse_nse_udiff_bhavcopy


def make_zip(csv_text: str) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("BhavCopy_NSE_CM_test.csv", csv_text)
    return buffer.getvalue()


def test_parse_nse_udiff_eq_series():
    csv_text = (
        "TradDt,TckrSymb,SctySrs,OpnPric,HghPric,LwPric,ClsPric,TtlTradgVol\n"
        "2026-12-15,RELIANCE,EQ,1500,1520,1490,1510,1234567\n"
        "2026-12-15,RELIANCE,BE,1500,1520,1490,1510,123\n"
    )
    rows = parse_nse_udiff_bhavcopy(make_zip(csv_text))
    assert len(rows) == 1
    assert rows[0]["symbol"] == "RELIANCE"
    assert rows[0]["series"] == "EQ"
    assert str(rows[0]["close_price"]) == "1510"
    assert rows[0]["volume"] == 1234567


def test_udiff_rejects_wrong_archive_and_missing_columns():
    with pytest.raises(ImportValidationError, match="ZIP"):
        parse_nse_udiff_bhavcopy(b"not a zip")
    with pytest.raises(ImportValidationError, match="missing required"):
        parse_nse_udiff_bhavcopy(make_zip("symbol,price\nABC,10\n"))
