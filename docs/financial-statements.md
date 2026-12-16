# Financial statements and metrics

The company API exposes three views over imported `financial_periods` facts:

- `GET /api/v1/companies/{id}/financials`: flat fact list (existing endpoint).
- `GET /api/v1/companies/{id}/financial-statements`: facts grouped by period, basis, statement, currency and unit, with source provenance retained.
- `GET /api/v1/companies/{id}/financial-metrics`: deterministic ratios by period.

## Canonical line-item contract

Automatic ratio calculations intentionally accept only exact canonical `line_item` identifiers and their expected statement:

| Identifier | Statement |
|---|---|
| `revenue`, `gross_profit`, `operating_profit`, `net_profit` | `income` |
| `current_assets`, `current_liabilities`, `total_debt`, `total_equity` | `balance_sheet` |
| `cash_from_operations` | `cash_flow` |

Calculated metrics: gross margin, operating margin, net margin, current ratio, debt-to-equity and operating-cash-flow-to-net-profit. Ratios are returned as decimal fractions (e.g. 0.15 = 15%), not percentages. Missing inputs and zero denominators return `null`. Values are never inferred from similarly named or issuer-specific concepts. A reviewed taxonomy mapping or CSV normalization step must explicitly map a source concept to the canonical key first.

## Limitations

- No valuation multiples are calculated because market capitalization and share-price data are not connected.
- The API groups facts without assuming completeness or silently filling missing periods.
- Currency and unit are kept in separate groups to avoid combining incompatible values.
- These metrics are calculation outputs, not investment recommendations.
