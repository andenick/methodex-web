# D12: `list_measures` — Data Provenance Record

Registry entry: **T09**. Implementation:
`src/methodex_mcp.py::list_measures`.

## What this covers

The index view over the measures corpus: enumerates published output tables,
optionally filtered by `statistic_id` or NIPA `section`, each with its
line-item change count. Companion to `get_table_history` (D11) — list first,
then pull one lineage.

## Signature

`list_measures(statistic_id=None, section=None)` → `{statistic_id, section,
n, measures: [{table_id, title, section, n_line_item_changes}]}`

## Sources used

- Measures (`measures.json`) — 14 NIPA-family tables in this repo's
  snapshot (see D11 for the coverage caveat).

## Method

Sequential filter over the in-memory measures store; count each measure's
`line_item_history` rows. Deterministic, no ranking.

## Limitations

- Same measures-corpus depth caveat as D11 (NIPA Section 1-family only in
  this snapshot; empty lineages common — surfaced as
  `n_line_item_changes: 0`, never padded).

## Public links

- Site data page: https://methodex.fyi/data
- BEA methodologies index: https://www.bea.gov/resources/methodologies

## Validation

`scripts/V01_validate.py` asserts the tool's unfiltered `n` equals the
shipped measures count (14).
