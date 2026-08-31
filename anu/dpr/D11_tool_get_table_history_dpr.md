# D11: `get_table_history` — Data Provenance Record

Registry entry: **T08**. Implementation:
`src/methodex_mcp.py::get_table_history`.

## What this covers

**How a published output table was defined over time.** For a published
table id (e.g. `BEA.NIPA.T1.1.5` — the GDP table), returns the table record
plus its line-item lineage across comprehensive revisions, each change linked
to the revision event and governing document that drove it. Answers "what
did this table actually measure in 1995 vs 2015?" at the table level.

## Signature

`get_table_history(table_id: str)` → `{table_id, title, section, presents,
key_series, statistic_ids, n_changes, line_item_history}` — or
`{error, did_you_mean}` for unknown ids.

## Sources used

- Measures (`measures.json`): published tables with `line_item_history` rows
  keyed to revision events. **This repo's snapshot ships 14 NIPA tables**
  (Sections 1+, e.g. `BEA.NIPA.T1.1.1` … `BEA.NIPA.T1.2.x`); the live
  deployment reports the same measure count (14).
- Events + documents for the linked changes and citations (D03, D02).

## Method

Normalize the id (uppercase, strip spaces); exact lookup in the measures
store; walk `line_item_history` in effective-date order, resolving each
row's `revision_event_id` to its event and governing document title. Unknown
ids get a did-you-mean candidate list (up to 10) from table ids and titles.

## Limitations

- **Lineage coverage is only as deep as the measures corpus**: this snapshot
  covers NIPA Section 1-family tables; non-NIPA producers' tables and deeper
  NIPA sections are not yet in the measures store (a scoped, documented
  limitation — not a silent gap).
- Several shipped measures carry empty `line_item_history` in this snapshot
  (the table exists; its lineage rows land with the next corpus refresh).

## Public links

- BEA NIPA Handbook (the definitions these tables implement):
  https://www.bea.gov/resources/methodologies/nipa-handbook
- BEA NIPA tables (the published tables themselves):
  https://apps.bea.gov/national/
- Site data page: https://methodex.fyi/data

## Validation

`scripts/V01_validate.py` asserts the shipped measure count (14) and that a
listed table id resolves through this tool.
