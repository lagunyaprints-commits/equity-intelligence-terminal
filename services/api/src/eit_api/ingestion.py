import csv
import io
from datetime import date
from typing import Any

from .normalization import FinancialNormalizationError, normalize_basis, normalize_exchange, parse_decimal

MAX_IMPORT_ROWS = 10000
PERIOD_TYPES = {"quarter", "half-year", "annual", "ttm"}
STATEMENTS = {"income", "balance_sheet", "cash_flow", "ratio"}


class ImportValidationError(ValueError):
    pass


def _read_csv(payload: bytes, required: set[str]) -> list[dict[str, str]]:
    if not payload:
        raise ImportValidationError("The uploaded CSV file is empty.")
    try:
        content = payload.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ImportValidationError("CSV must be UTF-8 encoded.") from exc
    reader = csv.DictReader(io.StringIO(content))
    if not reader.fieldnames:
        raise ImportValidationError("CSV header row is missing.")
    headers = {h.strip() for h in reader.fieldnames if h}
    missing = required - headers
    if missing:
        raise ImportValidationError("Missing required columns: " + ", ".join(sorted(missing)))
    rows = []
    for line_number, row in enumerate(reader, start=2):
        if not any((value or "").strip() for value in row.values()):
            continue
        if line_number > MAX_IMPORT_ROWS + 1:
            raise ImportValidationError(f"CSV exceeds the {MAX_IMPORT_ROWS} row limit.")
        rows.append({(key or "").strip(): (value or "").strip() for key, value in row.items()})
    return rows


def parse_company_rows(payload: bytes) -> list[dict[str, Any]]:
    required = {"name", "symbol", "exchange"}
    rows = _read_csv(payload, required)
    parsed = []
    seen = set()
    for line, row in enumerate(rows, start=2):
        try:
            name = row["name"].strip()
            symbol = row["symbol"].strip().upper()
            exchange = normalize_exchange(row["exchange"])
            if not name or not symbol:
                raise ImportValidationError("name and symbol cannot be blank")
            key = (exchange, symbol)
            if key in seen:
                raise ImportValidationError(f"Duplicate listing in file: {exchange}:{symbol}")
            seen.add(key)
            isin = row.get("isin") or None
            if isin and len(isin) != 12:
                raise ImportValidationError("ISIN must contain exactly 12 characters")
            parsed.append({
                "name": name, "symbol": symbol, "exchange": exchange, "isin": isin,
                "sector": row.get("sector") or None, "industry": row.get("industry") or None,
                "is_active": (row.get("is_active") or "true").lower() in {"true", "1", "yes"},
                "source_name": row.get("source_name") or "user_csv_import",
            })
        except (KeyError, FinancialNormalizationError, ImportValidationError) as exc:
            raise ImportValidationError(f"Row {line}: {exc}") from exc
    return parsed


def parse_financial_rows(payload: bytes) -> list[dict[str, Any]]:
    required = {"exchange", "symbol", "period_end", "period_type", "basis", "statement", "line_item", "value", "currency", "unit", "source_name"}
    rows = _read_csv(payload, required)
    parsed = []
    seen = set()
    for line, row in enumerate(rows, start=2):
        try:
            exchange = normalize_exchange(row["exchange"])
            symbol = row["symbol"].upper()
            period_end = date.fromisoformat(row["period_end"])
            period_start = date.fromisoformat(row["period_start"]) if row.get("period_start") else None
            period_type = row["period_type"].lower()
            basis = normalize_basis(row["basis"])
            statement = row["statement"].lower()
            line_item = row["line_item"]
            currency = row["currency"].upper()
            unit = row["unit"]
            source_name = row["source_name"]
            if period_type not in PERIOD_TYPES:
                raise ImportValidationError("period_type must be quarter, half-year, annual or ttm")
            if statement not in STATEMENTS:
                raise ImportValidationError("statement must be income, balance_sheet, cash_flow or ratio")
            if not symbol or not line_item or not currency or not unit or not source_name:
                raise ImportValidationError("symbol, line_item, currency, unit and source_name cannot be blank")
            key = (exchange, symbol, period_end, period_type, basis, statement, line_item)
            if key in seen:
                raise ImportValidationError("Duplicate financial fact in file for the same company, period and line item")
            seen.add(key)
            if len(currency) != 3:
                raise ImportValidationError("currency must be a 3-letter code")
            if period_start and period_start > period_end:
                raise ImportValidationError("period_start cannot be after period_end")
            parsed.append({
                "exchange": exchange, "symbol": symbol, "period_start": period_start,
                "period_end": period_end, "period_type": period_type, "basis": basis,
                "statement": statement, "line_item": line_item, "value": parse_decimal(row["value"]),
                "currency": currency, "unit": unit, "source_name": source_name,
                "source_document": row.get("source_document") or None,
            })
        except (KeyError, ValueError, FinancialNormalizationError, ImportValidationError) as exc:
            raise ImportValidationError(f"Row {line}: {exc}") from exc
    return parsed


def parse_market_price_rows(payload: bytes) -> list[dict[str, Any]]:
    """Parse the EIT canonical daily OHLCV CSV, not exchange-specific raw schemas."""
    required = {"exchange", "symbol", "trade_date", "close_price", "source_name"}
    rows = _read_csv(payload, required)
    parsed = []
    seen = set()
    for line, row in enumerate(rows, start=2):
        try:
            exchange = normalize_exchange(row["exchange"])
            symbol = row["symbol"].strip().upper()
            trade_date = date.fromisoformat(row["trade_date"])
            close_price = parse_decimal(row["close_price"])
            values = {
                "open_price": parse_decimal(row["open_price"]) if row.get("open_price") else None,
                "high_price": parse_decimal(row["high_price"]) if row.get("high_price") else None,
                "low_price": parse_decimal(row["low_price"]) if row.get("low_price") else None,
            }
            volume = int(row["volume"]) if row.get("volume") else None
            source_name = row["source_name"].strip()
            if not symbol or not source_name or close_price <= 0:
                raise ImportValidationError("symbol/source_name must be present and close_price must be positive")
            if volume is not None and volume < 0:
                raise ImportValidationError("volume cannot be negative")
            if any(value is not None and value <= 0 for value in values.values()):
                raise ImportValidationError("OHLC prices must be positive when supplied")
            if values["high_price"] is not None and values["low_price"] is not None and values["high_price"] < values["low_price"]:
                raise ImportValidationError("high_price cannot be below low_price")
            if values["high_price"] is not None and close_price > values["high_price"]:
                raise ImportValidationError("close_price cannot exceed high_price")
            if values["low_price"] is not None and close_price < values["low_price"]:
                raise ImportValidationError("close_price cannot be below low_price")
            key = (exchange, symbol, trade_date)
            if key in seen:
                raise ImportValidationError("Duplicate daily price for the same listing and date")
            seen.add(key)
            parsed.append({
                "exchange": exchange, "symbol": symbol, "trade_date": trade_date,
                "open_price": values["open_price"], "high_price": values["high_price"],
                "low_price": values["low_price"], "close_price": close_price,
                "volume": volume, "source_name": source_name,
                "source_document": row.get("source_document") or None,
            })
        except (KeyError, ValueError, FinancialNormalizationError, ImportValidationError) as exc:
            raise ImportValidationError(f"Row {line}: {exc}") from exc
    return parsed


def parse_nse_udiff_bhavcopy(payload: bytes, allowed_series: set[str] | None = None) -> list[dict[str, Any]]:
    """Parse NSE CM UDiFF Common Bhavcopy Final ZIP into canonical daily OHLCV rows.

    Only normal equity series are included by default. Raw source columns and
    the original ZIP should be archived separately for audit.
    """
    import re
    import zipfile
    from datetime import datetime

    if not payload or len(payload) > 25_000_000:
        raise ImportValidationError("Bhavcopy ZIP must be non-empty and no larger than 25 MB.")
    if not zipfile.is_zipfile(io.BytesIO(payload)):
        raise ImportValidationError("Expected the official NSE CM-UDiFF ZIP file.")
    allowed = allowed_series or {"EQ"}
    parsed: list[dict[str, Any]] = []
    seen: set[tuple[str, date]] = set()
    try:
        with zipfile.ZipFile(io.BytesIO(payload)) as archive:
            candidates = [item for item in archive.infolist() if item.filename.lower().endswith(".csv")]
            if len(candidates) != 1:
                raise ImportValidationError("Bhavcopy ZIP must contain exactly one CSV file.")
            item = candidates[0]
            if item.file_size > 50_000_000:
                raise ImportValidationError("Bhavcopy CSV expands beyond the 50 MB safety limit.")
            raw = archive.read(item)
        text = raw.decode("utf-8-sig")
        reader = csv.DictReader(io.StringIO(text))
        if not reader.fieldnames:
            raise ImportValidationError("UDiFF CSV header row is missing.")
        def norm(value: str) -> str:
            return re.sub(r"[^a-z0-9]", "", value.lower())
        columns = {norm(name): name for name in reader.fieldnames if name}
        aliases = {
            "symbol": ("tckrsymb", "tradingsymbol", "symbol"),
            "series": ("sctysrs", "series"),
            "date": ("traddt", "tradedate"),
            "open": ("opnpric", "openprice"),
            "high": ("hghpric", "highprice"),
            "low": ("lwpric", "lowprice"),
            "close": ("clspric", "closeprice"),
            "volume": ("ttltradgvol", "totaltradingvolume", "tottrdqty"),
        }
        resolved: dict[str, str] = {}
        for field, names in aliases.items():
            match = next((columns[name] for name in names if name in columns), None)
            if match is None and field not in {"series", "volume"}:
                raise ImportValidationError(f"UDiFF CSV is missing required {field} column.")
            if match:
                resolved[field] = match
        for line, row in enumerate(reader, start=2):
            symbol = (row.get(resolved["symbol"]) or "").strip().upper()
            series = (row.get(resolved.get("series", "")) or "").strip().upper()
            if not symbol or (series and series not in allowed):
                continue
            raw_date = (row.get(resolved["date"]) or "").strip()
            try:
                try:
                    trade_date = date.fromisoformat(raw_date[:10])
                except ValueError:
                    trade_date = datetime.strptime(raw_date, "%d-%b-%Y").date()
                def price(field: str):
                    raw_value = (row.get(resolved.get(field, "")) or "").strip()
                    return parse_decimal(raw_value) if raw_value else None
                open_price, high_price, low_price, close_price = (
                    price("open"), price("high"), price("low"), price("close")
                )
                volume_raw = (row.get(resolved.get("volume", "")) or "").strip()
                volume = int(volume_raw) if volume_raw else None
                if close_price is None or close_price <= 0:
                    continue
                if any(value is not None and value <= 0 for value in (open_price, high_price, low_price)):
                    raise ImportValidationError("OHLC prices must be positive.")
                if high_price is not None and low_price is not None and high_price < low_price:
                    raise ImportValidationError("High price cannot be below low price.")
                if high_price is not None and close_price > high_price:
                    raise ImportValidationError("Close price cannot exceed high price.")
                if low_price is not None and close_price < low_price:
                    raise ImportValidationError("Close price cannot be below low price.")
                if volume is not None and volume < 0:
                    raise ImportValidationError("Trading volume cannot be negative.")
                key = (symbol, trade_date)
                if key in seen:
                    raise ImportValidationError(f"Duplicate NSE symbol/date in UDiFF file: {symbol} {trade_date}")
                seen.add(key)
                parsed.append({
                    "exchange": "NSE", "symbol": symbol, "trade_date": trade_date,
                    "open_price": open_price, "high_price": high_price, "low_price": low_price,
                    "close_price": close_price, "volume": volume, "series": series or None,
                    "source_name": "NSE CM-UDiFF Bhavcopy",
                })
            except (ValueError, FinancialNormalizationError, ImportValidationError) as exc:
                raise ImportValidationError(f"UDiFF row {line}: {exc}") from exc
    except zipfile.BadZipFile as exc:
        raise ImportValidationError("Invalid or corrupt NSE Bhavcopy ZIP.") from exc
    return parsed


def parse_nse_security_master(payload: bytes) -> list[dict[str, Any]]:
    """Parse NSE MII security master CSV or CSV.GZ; keep EQ-series listings."""
    import gzip
    import re

    if not payload or len(payload) > 30_000_000:
        raise ImportValidationError("Security master must be non-empty and no larger than 30 MB.")
    try:
        raw = gzip.decompress(payload) if payload[:2] == bytes((0x1f, 0x8b)) else payload
        if len(raw) > 100_000_000:
            raise ImportValidationError("Decompressed security master exceeds 100 MB.")
        content = raw.decode("utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        raise ImportValidationError("Security master must be a valid UTF-8 CSV or GZIP CSV.") from exc
    reader = csv.DictReader(io.StringIO(content))
    if not reader.fieldnames:
        raise ImportValidationError("Security master CSV header row is missing.")
    def norm(value: str) -> str:
        return re.sub(r"[^a-z0-9]", "", value.lower())
    columns = {norm(name): name for name in reader.fieldnames if name}
    aliases = {
        "symbol": ("tckrsymb", "symbol"),
        "series": ("sctysrs", "series"),
        "name": ("fininstrmnm", "name", "securityname", "secname"),
        "isin": ("isin", "isinno", "isinno"),
        "delete": ("delflg", "deleteflag"),
    }
    resolved = {}
    for field, names in aliases.items():
        found = next((columns[name] for name in names if name in columns), None)
        if found:
            resolved[field] = found
    for required in ("symbol", "series", "name", "isin"):
        if required not in resolved:
            raise ImportValidationError(f"Security master is missing required {required} column.")
    parsed = []
    seen = set()
    for line, row in enumerate(reader, start=2):
        symbol = (row.get(resolved["symbol"]) or "").strip().upper()
        series = (row.get(resolved["series"]) or "").strip().upper()
        if not symbol or series != "EQ":
            continue
        if resolved.get("delete") and (row.get(resolved["delete"]) or "").strip().upper() == "Y":
            continue
        name = (row.get(resolved["name"]) or "").strip()
        isin = (row.get(resolved["isin"]) or "").strip().upper()
        if not name or len(isin) != 12:
            raise ImportValidationError(f"Security master row {line}: invalid name or 12-character ISIN.")
        if not re.fullmatch(r"[A-Z]{2}[A-Z0-9]{10}", isin):
            raise ImportValidationError(f"Security master row {line}: invalid ISIN format.")
        if symbol in seen:
            raise ImportValidationError(f"Duplicate NSE EQ symbol in security master: {symbol}")
        seen.add(symbol)
        parsed.append({
            "name": name[:240], "symbol": symbol, "exchange": "NSE",
            "isin": isin, "is_active": True, "source_name": "NSE MII Security File",
        })
        if len(parsed) > MAX_IMPORT_ROWS:
            raise ImportValidationError(f"Security master exceeds the {MAX_IMPORT_ROWS} EQ row limit.")
    if not parsed:
        raise ImportValidationError("No valid EQ-series equity listings were found.")
    return parsed
