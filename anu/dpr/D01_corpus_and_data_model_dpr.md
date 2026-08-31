# D01: The Methodex corpus and data model — Data Provenance Record

## What this covers

The public-domain corpus the 13 MCP tools serve, the five-entity data model it
is stored in, the corpus state files shipped in this repo, and the honest drift
between this repo's snapshot and the live deployment. Every tool DPR (D04–D16)
reads from the entities documented here.

## What Methodex is (and is not)

Methodex is a **methodology reference**, not a data site. It documents how
economic statistics are **constructed, revised, and governed**: which handbook
edition was in force at a date, what changed and when, with citations to the
governing document and page. It serves **no observation-level time series** —
the data vintages are pointers to ALFRED/FRED (see D13), never values.

Consequently this `anu/` package contains **no fetch/construct data scripts**.
There is nothing to fetch from an API and no series construction to reproduce.
The site's artifact is the served corpus + the 13-tool API over it, and that is
what this package documents.

## The five-entity data model

Shipped as four JSON files under `Technical/campaign/state/` (public-domain
filtered; the internal acquisition/campaign state is deliberately not shipped):

| Entity | File | Unit | What it is |
|---|---|---|---|
| Statistic | `statistics.json` | one economic statistic | canonical `statistic_id` (e.g. `US.BLS.CPI_U`), name, family, producer, geography, aliases, first published, `data_vintage_source` (ALFRED/FRED pointer) |
| MethodologyDocument | `methodology_documents.json` | one governing document | title, producer, `doc_type`, edition, publication date, geography, linked `statistic_ids`, full provenance incl. license, `md5` as key, optional `supersedes`/`superseded_by` edition-chain links |
| RevisionEvent | `revision_events.json` | one methodology change | `event_id`, `statistic_id`, effective date, `type` (11-way typology), description, magnitude/direction, `concept_ids`, citation (governing document md5 + page), optional `data_vintage_link`, verification record |
| Measure | `measures.json` | one published output table | `table_id` (e.g. `BEA.NIPA.T1.1.5`), title, NIPA section, `key_series`, linked statistic_ids, `line_item_history` rows linked to revision events |
| (derived) Concept vocabulary | carried on events | ~900 concept ids | e.g. `owners_equivalent_rent`, `hedonic` — the join key for concept-level history (D10) |

Edition chains (document A supersedes document B) are the backbone of
"what was in force then" reasoning in `get_methodology` (D05).

## Corpus counts — two honest snapshots

| Measure | This repo's snapshot (shipped state) | Live deployment (2026-08-13 manifest) |
|---|---|---|
| Documents | 957 | 954 |
| Revision events | 392 | 591 |
| Statistic entities | 80 | 98 |
| Statistics with served histories | 59 | 84 |
| Measures (published tables) | 14 | 14 |
| Adversarially verified events | 15 | 585 |
| Events with vintage link | 180 | (live reports higher) |
| Documents in edition chains | 169 | (live reports higher) |
| Document publication span | 1879–2026 | 1879–2026 |
| Event effective span | 1891–2028 | 1891–2028 |

The repo snapshot is the June–July 2026 state frozen at the last public-repo
sync; the live site has since absorbed the adversarial-verification pass (585
of 591 events verified) and a corpus refresh. **The drift is surfaced, not
hidden**: the authoritative live count is always `methodex_status()` (D15) —
this package's validator pins the *repo* counts so silent divergence of this
package from this repo's own state is a hard failure.

## Source

- **Name**: US federal statistical agencies' methodology documents (see D02)
- **URL**: https://methodex.fyi/docs (public catalogue); this repo ships the state JSONs
- **License**: US-Gov public domain (17 U.S.C. §105) — every shipped document
- **Retrieved**: repo snapshot 2026-07; verified for this package 2026-08-31
- **Format**: JSON state files (in-memory stores in the MCP server)

## Construction method (how the corpus was built — summarized)

1. **Acquisition**: methodology PDFs harvested from the producers' public sites
   (see D02 for families), deduplicated against existing holdings.
2. **License carve**: each document classified `US-Gov public domain` iff the
   producer is a US federal agency and geography is US (17 U.S.C. §105); all
   international/academic/unknown material is excluded from the public layer.
3. **Extraction**: text extraction of each document; revision events recorded
   with citation (governing document md5 + page) — see D03.
4. **Entity merge**: statistics, documents, events, measures merged into the
   four state JSONs; edition chains linked.
5. **Public-only filter**: at load time (env `METHODEX_PUBLIC_ONLY=1`, the
   hosted posture), every store is filtered once so non-public material is
   physically absent from memory — no tool can leak it.

The acquisition/extraction campaign itself is internal research workspace and
is **not** part of this repo; what ships is its public-domain output state and
the tools over it.

## Known issues

- Repo vs live drift (table above) — intentional, documented, validator-pinned.
- Statistic↔document binding for three flagship statistics still uses an MVP
  title/producer heuristic (documented in D05).
- Measure coverage is 14 NIPA tables in this snapshot — the table-history
  tools are as deep as the measures corpus (D11, D12).

## Validation

`scripts/V01_validate.py` cross-checks this package against the shipped state:
the 13 registry tool names must equal the `TOOLS` list in `src/methodex_mcp.py`,
`methodex_status()` under `METHODEX_PUBLIC_ONLY=1` must report `tools: 13`, and
the counts in `series_registry.json.corpus_snapshot_in_repo` must equal what
the shipped state actually serves. See `scripts/README.md`.
