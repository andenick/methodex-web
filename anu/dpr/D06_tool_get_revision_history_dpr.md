# D06: `get_revision_history` — Data Provenance Record

Registry entry: **T03**. Implementation:
`src/methodex_mcp.py::get_revision_history`.

## What this covers

The ordered methodology revision history of one statistic — every recorded
change (oldest → newest), optionally bounded by year window and optionally
restricted to adversarially-verified events. The backbone of the site's
interactive revision timelines.

## Signature

`get_revision_history(statistic_id: str, from_year=None, to_year=None,
verified_only: bool = False)` → `{statistic_id, from, to, n, events}`

Each event view carries: effective date/year, type (11-way typology, D03),
description, magnitude/direction, concept ids, citation (governing document
title, md5, page, n_sources), optional vintage link, and the `verified` flag.

## Sources used

- Revision events (`revision_events.json`) — extraction, typology, citation
  and verification model documented in D03.
- Documents (for the citation views) — D02.
- Statistics (for names/families) — D01.

## Method

Filter by `statistic_id`; parse years from the bounds; apply
`from_year ≤ effective_year ≤ to_year`; apply `verified_only` (keeps only
events whose adversarial verification is `true`); attach provenance views;
sort by `(effective_year, type)`. **Undated events are included only in
unbounded (full-history) queries** — an undated event has no well-defined
place inside a requested window.

## Limitations

- Verification coverage in this repo's snapshot is 15/392 events (D03);
  the live deployment is verification-complete (585/591). Use
  `verified_only=True` when the check matters to you.
- Window semantics are year-granular (dates parse to years).

## Public links

- Site timeline UI (this tool's payload, rendered):
  https://methodex.fyi/statistic/US.BLS.CPI_U
- Public CSV of the same events:
  https://methodex.fyi/download/revision_events.csv

## Validation

`scripts/V01_validate.py` runs this tool on a flagship statistic and asserts
the returned count matches the shipped state's per-statistic event count.
