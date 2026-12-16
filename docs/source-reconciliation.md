# Source reconciliation

The reconciliation engine compares normalized financial facts from multiple sources.
A fact is comparable only when exchange, symbol, period end/type, reporting basis,
statement, line item, currency and unit all match.

Statuses:
- `single_source`: only one candidate exists; this is not independently verified.
- `matched`: values are identical.
- `matched_within_tolerance`: values differ only within the configured relative or absolute tolerance.
- `conflict`: a material difference exists and requires human review.

The engine deliberately does not choose a winning source or overwrite a stored value.
Every candidate's source name and value remain visible. The default relative tolerance
is 0.01%; set absolute tolerance explicitly when the source's unit/rounding convention
requires it. Tolerances must be reviewed for the relevant financial line item.

This is currently a pure service module, not yet exposed as a public API endpoint.
No exchange or issuer data is fetched automatically. Source documents and permissions
must be verified before automated collection or redistribution.
