# Methodex — Anu Documentation Package

This `anu/` directory is the Anu provenance package for the Methodex site.
**Methodex is a methodology reference, not a data site**: it documents how
economic statistics are constructed, revised, and governed. Its artifact is
not a dataset built by scripts — it is a public-domain corpus of governing
documents plus the **13-tool MCP API** (https://mcp.methodex.fyi) that serves
the construction-and-revision history of U.S. economic statistics, with
citations. So this package is a **documentation package** (the same honest
posture as the Vlad corpus package): it documents what each tool covers,
the sources it serves, and how it computes answers — and it contains **no
fetch/construct data scripts**, because there is no data pipeline.

## What's in here

- `series_registry.json` — the canonical registry: one entry per tool
  (`T01..T13`), each with what it covers, its signature, the corpus
  entities it reads, its computation method, public links to the governing
  methodology manuals (BEA NIPA Handbook, BLS Handbook of Methods,
  ALFRED/FRED), and its DPR pointer. A `corpus_snapshot_in_repo` block pins
  the counts of the corpus state shipped in this repo.
- `dpr/` — 16 Data Provenance Records:
  - `D01` the corpus & five-entity data model (what the tools serve);
  - `D02` the source document families (18 US federal producers, with
    public URLs; the license basis 17 U.S.C. §105);
  - `D03` revision-event extraction, the 11-way typology, citation model,
    and the honest state of adversarial verification;
  - `D04–D16` one DPR per tool (all 13), each documenting sources, method,
    and limitations.
- `scripts/V01_validate.py` — the one reproducible computation: validates
  this package against the corpus state actually shipped in this repo.
  Stdlib only; `python anu/scripts/V01_validate.py`.
- `requirements.txt` — none needed (documented inside).

## The 13 tools at a glance

| id | tool | what it answers |
|---|---|---|
| T01 | `resolve_statistic` | "cost of living index" → `US.BLS.CPI_U` |
| T02 | `get_methodology` | **the killer query**: what governed a statistic as of a date |
| T03 | `get_revision_history` | every methodology change for a statistic, in order |
| T04 | `diff_methodology` | what changed between two dates |
| T05 | `search_methodology` | exact keyword search over events + documents |
| T06 | `get_document` | one governing document + provenance, by md5 |
| T07 | `get_concept_history` | history of one measurement concept |
| T08 | `get_table_history` | how a published table (e.g. `BEA.NIPA.T1.1.5`) was defined over time |
| T09 | `list_measures` | index of published tables |
| T10 | `get_vintage_data` | the ALFRED/FRED data vintage in force at a date |
| T11 | `get_methodology_timeline` | markdown / Mermaid timeline of a statistic's methodology |
| T12 | `methodex_status` | corpus coverage + quality snapshot (live counts authority) |
| T13 | `semantic_search` | meaning-based (TF-IDF cosine) search — no external API |

Live endpoint: https://mcp.methodex.fyi (Streamable-HTTP MCP; machine
endpoint — requires the `Accept: text/event-stream` header). Human-readable
face: https://methodex.fyi.

## The corpus (what every tool serves)

Public-domain **US federal statistical methodology documents** — BEA, BLS,
Census, Federal Reserve, FFIEC, Treasury, and 12 more producers (D02) —
served exclusively under a public-only carve (17 U.S.C. §105; see D01).
This repo ships a snapshot of the corpus state under
`Technical/campaign/state/`; the live deployment is refreshed ahead of the
repo, so counts drift (pinned and documented in D01 and D15 — the live
authority is the `methodex_status` tool).

## Honest scope statement

- **No data series are constructed here.** Methodex serves methodology
  metadata (events, citations, governing editions) and *pointers* to data
  vintages (ALFRED/FRED URLs); it never serves observation values.
- **What is reproducible**: the 13 tools' behavior (this repo ships the
  implementation and the state it reads) and this package's agreement with
  that state (V01).
- **What is not reproducible here**: the acquisition/extraction campaign
  that built the corpus (internal research workspace) and the live
  deployment's fresher corpus.

## Public downloads (the site's data surface)

- https://methodex.fyi/download/bundle.zip — all three public CSV datasets
  (statistics, revision events, documents) + README
- https://methodex.fyi/download/revision_events.csv
- https://methodex.fyi/download/statistics.csv
- https://methodex.fyi/download/documents.csv

## Key public references

- BEA NIPA Handbook: https://www.bea.gov/resources/methodologies/nipa-handbook
- BLS Handbook of Methods: https://www.bls.gov/opub/hom/
- ALFRED (vintage data): https://alfred.stlouisfed.org/ · FRED: https://fred.stlouisfed.org/
