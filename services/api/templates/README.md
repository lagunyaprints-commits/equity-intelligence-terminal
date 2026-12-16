# Data import templates

- `company_master.csv`: exchange security master.
- `financial_facts.csv`: normalized financial facts.
- `market_prices.csv`: canonical OHLCV CSV for generic approved imports.

For NSE CM-UDiFF daily cash-market prices, upload the original official ZIP directly to `POST /api/v1/admin/import/nse-udiff-bhavcopy-zip`. Do not unzip or re-save it first; the API archives the original ZIP and parses the CSV inside. Only EQ series is imported by default. Companies must already exist in the company master under their NSE symbols.
