# D05: `get_methodology` — Data Provenance Record

Registry entry: **T02** — the killer tool. Implementation:
`src/methodex_mcp.py::get_methodology`.

## What this covers

**What methodology governed a statistic as of a date.** For a `statistic_id`
and `as_of_date`, returns (a) the governing handbook/manual editions in force
then — the three most recent `manual`/`handbook` documents published on or
before the date — and (b) every methodology revision event that had taken
effect by then, each with its citation. This is the query with no prior art:
"How was U.S. GDP measured in 1985, and what governed it then?"

## Signature

`get_methodology(statistic_id: str, as_of_date)` → `{statistic_id, as_of_date,
name, data_vintage_source, governing_documents_in_force,
methodology_changes_up_to_date, summary}`

## Sources used

- **Documents** (`methodology_documents.json`): `doc_type ∈ {manual,
  handbook}`, publication date, statistic bindings, edition chains (D02).
- **Revision events** (`revision_events.json`): bounded history via
  `get_revision_history` (D06), each cited to its governing document + page (D03).
- **Statistics** (`statistics.json`): canonical name and vintage pointer.

## Method

1. Parse the year from `as_of_date`.
2. Governing documents: filter to this statistic's documents of the governing
   class with publication year ≤ as-of year; sort descending; keep top 3.
3. Changes: all revision events effective ≤ as-of year, oldest first.
4. Return name + `data_vintage_source` so the caller can pair this with
   `get_vintage_data` (D13) — methodology and data vintage side by side.

**Statistic↔document binding** uses each document's `statistic_ids` list,
plus a documented MVP fallback heuristic for three flagship statistics
(CPI-U: producer BLS + "consumer price"/"cpi" in title; real GDP: BEA +
"national income"/"nipa"/"gross domestic"; I-O: BEA + "input-output").
Where a canonical binding exists it wins.

## Limitations

- The top-3 governing window is a presentation choice, not a claim that only
  three editions ever governed the statistic; the full event history is
  returned alongside.
- The MVP heuristic binding (three statistics) can attach a same-producer
  manual that is not strictly governing — flagged in code comments and here.

## Public links (the governing manual families this tool serves)

- BEA NIPA Handbook: https://www.bea.gov/resources/methodologies/nipa-handbook
- BLS Handbook of Methods (CPI chapter): https://www.bls.gov/opub/hom/cpi/
- BEA methodologies index: https://www.bea.gov/resources/methodologies
- Worked example on the site: https://methodex.fyi/statistic/US.BLS.CPI_U

## Validation

`scripts/V01_validate.py` imports the shipped module and asserts the tool
returns the killer-query shape for `US.BLS.CPI_U` at a historical date.
