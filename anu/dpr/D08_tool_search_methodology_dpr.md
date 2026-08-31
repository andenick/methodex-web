# D08: `search_methodology` — Data Provenance Record

Registry entry: **T05**. Implementation:
`src/methodex_mcp.py::search_methodology`.

## What this covers

Exact **keyword search** across the corpus's text surface: revision-event
descriptions and concept ids, plus document titles. Optionally scoped to one
statistic. The substring counterpart to `semantic_search` (D16).

## Signature

`search_methodology(query: str, statistic_id=None, limit=15)` →
`{query, n, results}` where each result is `{kind: 'event'|'document', ...}`
with full provenance views.

## Sources used

- Events (descriptions + concept ids) — D03.
- Documents (titles) — D02.

## Method

Case-insensitive substring match of the query against the indexed fields;
when `statistic_id` is given, events are filtered by id and documents by
binding (including the D05 heuristic for the three flagship statistics);
results are returned in recall order up to `limit`. No ranking model, no
index structure — a scan over the in-memory public-filtered stores.

## Limitations

- Substring semantics: "hedonic" matches; a paraphrase will not (use D16).
- Result order is scan order, not relevance.

## Public links

- Explorer search UI: https://methodex.fyi/explore

## Validation

`scripts/V01_validate.py` runs a fixed known-present query and asserts a
non-empty, provenance-carrying result.
