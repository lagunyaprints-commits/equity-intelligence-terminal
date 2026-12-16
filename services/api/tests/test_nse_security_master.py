import gzip

import pytest

from eit_api.ingestion import ImportValidationError, parse_nse_security_master


CSV = (
    "FinInstrmId,TckrSymb,SctySrs,FinInstrmNm,ISIN,DelFlg\n"
    "1,RELIANCE,EQ,Reliance Industries Limited,INE002A01018,N\n"
    "2,ABC,BE,ABC Limited,INE000A01000,N\n"
    "3,OLDCO,EQ,Old Company Limited,INE111A01025,Y\n"
)


def test_security_master_parses_gzip_and_filters_eq_active():
    rows = parse_nse_security_master(gzip.compress(CSV.encode()))
    assert len(rows) == 1
    assert rows[0]["symbol"] == "RELIANCE"
    assert rows[0]["name"] == "Reliance Industries Limited"
    assert rows[0]["isin"] == "INE002A01018"
    assert rows[0]["exchange"] == "NSE"


def test_security_master_rejects_missing_columns_and_duplicate_symbols():
    with pytest.raises(ImportValidationError, match="missing required"):
        parse_nse_security_master(b"symbol,name\nABC,ABC Limited\n")
    duplicate = CSV.replace(
        "2,ABC,BE,ABC Limited,INE000A01000,N\n",
        "2,RELIANCE,EQ,Duplicate Limited,INE002A01018,N\n",
    )
    with pytest.raises(ImportValidationError, match="Duplicate"):
        parse_nse_security_master(duplicate.encode())
