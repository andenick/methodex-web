# D07: `diff_methodology` — Data Provenance Record

Registry entry: **T04**. Implementation:
`src/methodex_mcp.py::diff_methodology`.

## What this covers

**What changed between two dates.** Returns the revision events with
`date_a < effective ≤ date_b` for one statistic — the delta view a researcher
wants before running any break analysis ("what changed between 1985 and
2015?"), with optional `verified_only` restriction.

## Signature

`diff_methodology(statistic_id: str, date_a, date_b, verified_only: bool =
False)` → `{statistic_id, from, to, n_changes, changes}`

## Sources used

Same entities as D06 (events with citations, D03); the sources for the
underlying documents are the US-Gov producer families of D02.

## Method

Parse years from both dates; sort the pair (the tool tolerates reversed
arguments); apply the **half-open window** `year_a < effective_year ≤
year_b` — a change effective in the boundary year counts, one effective in
`date_a`'s year does not (it belongs to the "before" state); attach
provenance; sort by effective year.

The half-open convention is deliberate: `diff(A, B)` measures the methodology
movement *out of* the state at A and *into* the state at B, so chaining
`diff(1980,1990)` + `diff(1990,2000)` counts every change exactly once.

## Limitations

- Year-granular boundaries (same as D06).
- Undated events never appear in diffs (they cannot be placed in a window).
- Verified-only semantics identical to D06's caveat.

## Public links

- Worked example on the site: https://methodex.fyi/statistic/US.BEA.GDP.REAL
- The site's About page documents the killer-query pattern:
  https://methodex.fyi/about

## Validation

`scripts/V01_validate.py` diffs a known window on a flagship statistic and
asserts the count equals the corresponding bounded `get_revision_history`
count (the two tools must agree on window semantics).
