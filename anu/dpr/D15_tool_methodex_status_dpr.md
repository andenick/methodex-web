# D15: `methodex_status` — Data Provenance Record

Registry entry: **T12**. Implementation:
`src/methodex_mcp.py::methodex_status`.

## What this covers

The corpus's self-report. Without arguments: coverage + quality counts for
the whole graph (documents, events, statistics, measures, verified events,
edition-chain links, events-by-family) — including `public_only_mode`, so a
caller always knows which serving posture answered. With a `statistic_id`: a
per-statistic **data card** (events, documents, verification rate, year
span, event types, vintage link).

## Signature

`methodex_status(statistic_id=None)` → corpus counts, or a per-statistic
data card.

## Sources used

All four shipped state files (D01). This is the **live authority** for every
count this package cites — where the anu registry or DPRs state a number,
`methodex_status()` on the same state is the check (and the validator pins
them together).

## Method

Direct aggregation over the in-memory public-filtered stores; family counts
via join of events to statistics.

## Honest count reconciliation (why this matters)

| Count | This repo's snapshot | Live deployment (2026-08-13) |
|---|---|---|
| documents | 957 | 954 |
| events | 392 | 591 |
| statistic entities | 80 | 98 |
| statistics with events | 59 | 84 |
| measures | 14 | 14 |
| verified events | 15 | 585 |

The repo snapshot predates the verification pass and the latest corpus
refresh; the live site leads. This DPR cites both, and the validator pins
the repo column so **this package** cannot drift from **this repo's own
state** — the live column is reported by the tool itself at
https://methodex.fyi.

## Public links

- Landing page (topline counts): https://methodex.fyi/
- About (public-only guarantee): https://methodex.fyi/about

## Validation

`scripts/V01_validate.py` runs this tool against the shipped state and pins
every `corpus_snapshot_in_repo` figure in `series_registry.json` to it.
