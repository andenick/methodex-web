# D10: `get_concept_history` — Data Provenance Record

Registry entry: **T07**. Implementation:
`src/methodex_mcp.py::get_concept_history`.

## What this covers

The revision history of one **measurement concept** — every event touching a
concept (e.g. `owners_equivalent_rent`, `hedonic`, `chained_dollar`),
across all statistics, oldest → newest. A definitional change usually
ripples across many statistics sharing the concept; this is the cross-cutting
view.

## Signature

`get_concept_history(concept: str)` → `{concept, n, events}` (full
provenance-carrying event views).

## Sources used

- Events: `concept_ids` tags + description text (D03). The concept
  vocabulary in this repo's snapshot is ~900 distinct ids (e.g.
  `owners_equivalent_rent`, `hedonic`, `2020_census`, `1986_tax_reform`).
- Documents for the citations (D02).

## Method

Case-insensitive substring match of the concept token against each event's
`concept_ids` (canonical tags) and, as a fallback, the description text;
provenance attached; sorted by effective year. Substring (not exact) so
`hedonic` also surfaces `hedonic_quality_adjustment`-style tags.

## Limitations

- Substring matching can over-match short concept tokens inside longer
  words; prefer specific concept ids for precise work.
- Concept tagging discipline varies across the extraction campaign's eras —
  coverage is richer for recent events.
- The concept vocabulary is not a controlled ontology (no per-concept
  definitions; use `search_methodology`/`semantic_search` for discovery).

## Public links

- Explorer: https://methodex.fyi/explore
- BLS Handbook of Methods (where many price-measurement concepts are
  defined): https://www.bls.gov/opub/hom/

## Validation

`scripts/V01_validate.py` queries a known concept present in the shipped
state and asserts non-empty, cited results.
