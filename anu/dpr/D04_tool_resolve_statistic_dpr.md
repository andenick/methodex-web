# D04: `resolve_statistic` — Data Provenance Record

Registry entry: **T01**. Implementation: `src/methodex_mcp.py::resolve_statistic`.

## What this covers

The entry-point tool: maps a free-text query ("cost of living index", "GDP",
"payroll survey") to canonical `statistic_id`(s) (e.g. `US.BLS.CPI_U`). Every
other tool keys on the canonical id, so resolution is step one of every
workflow.

## Signature

`resolve_statistic(query: str)` → `{query, matches: [{statistic_id, name, family}]}`

## Sources used

- Statistics entities (`Technical/campaign/state/statistics.json`,
  public-domain-filtered): `statistic_id`, canonical `name`, registered
  `aliases` — see D01 (data model) and D02 (the statistics' producing agencies).

## Method

Bidirectional case-insensitive substring matching of the query against the
concatenation of id + name + aliases; a match also fires when an alias is
contained in the query (so "seasonally adjusted GDP" resolves via the GDP
alias). Pure in-memory lookup over the static list — no network, no fuzzy
model, deterministic.

## Limitations

- Substring semantics: a query that matches nothing returns an empty list
  (no did-you-mean at this layer; `get_table_history` has one for tables).
- Alias coverage is only as good as the registered aliases in the snapshot.

## Public links

- Explorer UI over the same entity list: https://methodex.fyi/explore
- MCP endpoint: https://mcp.methodex.fyi (Streamable-HTTP; requires
  `Accept: text/event-stream` — machine endpoint, not a web page)

## Validation

Covered by `scripts/V01_validate.py` (tool present in the shipped `TOOLS`
list and importable from the shipped state).
