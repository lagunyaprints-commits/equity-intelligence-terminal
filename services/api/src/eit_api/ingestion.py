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
