# D03: Revision-event extraction and verification — Data Provenance Record

## What this covers

How the corpus's revision events (the payload every history/diff/timeline tool
serves) were extracted, the 11-way event typology, the citation model, and the
honest state of adversarial verification in this repo's snapshot vs the live
deployment.

## The revision-event record

Each event is one documented change in how a statistic was constructed,
measured, classified, or presented:

- `event_id`, `statistic_id` (canonical id, see D01)
- `effective_date` — when the change took effect (span in this snapshot:
  **1891–2028**; future-dated events are announced changes not yet in force)
- `type` — 11-way typology (below)
- `description` — what changed, in words
- `magnitude` / `direction` — optional effect size where the source states one
- `concept_ids` — the measurement concepts touched (e.g.
  `owners_equivalent_rent`, `hedonic`; ~900 distinct concepts in this snapshot)
- **citation** — governing `document_md5` + `page`: every event points at the
  specific document (and page, where recorded) that establishes it
- optional `data_vintage_link` — FRED/ALFRED series pointer for vintage
  cross-linking (180 events in this snapshot)
- `verification` — adversarial-verification record (below)

## Event typology (this repo's snapshot, 392 events)

| type | Count | |
|---|---|---|
| standard_adoption | 63 | adopting a new statistical standard |
| definitional_change | 43 | what is measured changed |
| source_or_sample_change | 42 | source data or sample changed |
| coverage_change | 33 | scope of coverage changed |
| reclassification | 30 | classification scheme changed |
| formula_or_index_method_change | 24 | the formula/index method changed |
| presentation_change | 17 | presentation only (no level effect) |
| reweighting | 16 | weights re-based |
| base_year_rebasing | 7 | index base year moved |
| seasonal_adjustment_change | 4 | seasonal-adjustment method changed |
| other | 113 | documented changes outside the taxonomy |

The heavy `other` share is an honest limitation of the extraction campaign's
early typology discipline; reclassification of those events is ongoing work.

## Citation model

No event exists without a governing document: the citation chain is
`event → governing_document_md5 → document record (D02)` with an optional page.
The tools surface this directly — every event view returned by
`get_revision_history` (D06), `diff_methodology` (D07), `get_concept_history`
(D10), and the timelines (D11/D14) carries `citation.document`, `citation.md5`,
`citation.page`, and `citation.n_sources`.

## Verification model (honest state)

Events are **adversarially verified**: each event's claim is checked against
its cited source, with dispositions recorded per event. The two snapshots:

- **This repo's snapshot**: 15 of 392 events carry the verification pass — the
  snapshot predates the verification campaign's completion.
- **Live deployment (2026-08-13)**: 585 of 591 events verified (true), with
  every served event dispositioned (true / false / documented-uncheckable).

Two implications, stated plainly:

1. The unverified majority in this repo's snapshot should be treated as
   **cited but not adversarially checked**; `verified_only=True` exists on the
   history/diff tools (D06, D07) precisely so consumers can restrict to
   verified events.
2. The verified-event flag travels with the data, and the tools surface it
   (`verified` field on every event view; ✓ marker in rendered timelines).

## Source

- **Name**: extraction from the governing documents themselves (D02 families)
- **URL**: events are not downloadable as a standalone file from an external
  source — they are the project's research product, citable to their governing
  documents; the public CSV is served at https://methodex.fyi/download/revision_events.csv
- **License**: US-Gov public domain (derived from, and citing, US-Gov documents)
- **Retrieved**: rolling extraction campaign; repo snapshot 2026-07; verified 2026-08-31
- **Format**: JSON state (`Technical/campaign/state/revision_events.json`);

## Construction method

1. Text extraction of each governing document (the acquisition pipeline is
   internal; see D01 §"Construction method").
2. Event capture: methodology changes recorded with type, effective date,
   description, concepts, and the md5+page citation of the governing passage.
3. Entity merge into the state JSON; statistic/concept join keys normalized.
4. Adversarial verification pass (live deployment): each event's claim checked
   against its cited source; disposition recorded on the event.
5. Public-only filter: events whose governing document is non-public are
   dropped, so no in-copyright material can surface through any tool.

## Known issues

- 113 of 392 events typed `other` (above).
- This repo's snapshot predates full verification (15/392 vs live 585/591) —
  use `verified_only=True` for verified-only consumption, and prefer the live
  site for the verification-complete corpus.
- Undated events exist and are served only in unbounded history queries (D06).

## Validation

`scripts/V01_validate.py` checks the event-type and verification totals cited
in this DPR against the shipped state (392 events; per-type counts; 15
verified), so this document cannot silently drift from the data it describes.
