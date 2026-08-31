# D02: Source document families — Data Provenance Record

## What this covers

The producers and document families that make up the public-domain corpus the
13 tools serve, with public URLs where the same methodology material can be
obtained today. This is the "sources" half of every tool's provenance: each
RevisionEvent cites one of these documents by md5 + page.

## Corpus composition (this repo's snapshot, 957 documents, all US, all US-Gov public domain)

### By producer (raw `producer_id` values as shipped)

| Producer (`producer_id`) | Docs | Canonical public source for the same methodology material |
|---|---|---|
| FederalReserve | 235 | https://www.federalreserve.gov/data/ (statistical releases + methodology) |
| Census | 219 | https://www.census.gov/ (per-program methodology pages) |
| BEA | 212 | https://www.bea.gov/resources/methodologies |
| FFIEC | 120 | https://www.ffiec.gov/ (Call Report forms & instructions) |
| BLS | 77 | https://www.bls.gov/opub/hom/ (Handbook of Methods) |
| Treasury | 48 | https://home.treasury.gov/ |
| HMDA | 15 | https://www.consumerfinance.gov/data-research/hmda/ |
| FHFA | 9 | https://www.fhfa.gov/ |
| US EIA | 4 | https://www.eia.gov/ |
| NCHS (CDC) | 3 | https://www.cdc.gov/nchs/ |
| US EPA | 3 | https://www.epa.gov/ |
| NewYorkFed | 3 | https://www.newyorkfed.org/ |
| US Census Bureau (CES) | 2 | https://www.census.gov/ |
| NCES | 2 | https://nces.ed.gov/ |
| IRS | 2 | https://www.irs.gov/ |
| Fed | 1 | https://www.federalreserve.gov/ |
| U.S. Census Bureau (J.M. Abowd / authors) | 1 | https://www.census.gov/ |
| CFTC | 1 | https://www.cftc.gov/ |

### By document type

| doc_type | Count | Role in the methodology graph |
|---|---|---|
| codebook | 178 | variable definitions (what a published variable means) |
| technical_paper | 174 | methodology papers behind a statistic |
| stress_test_methodology | 143 | supervisory stress-test methodology (Fed/FFIEC family) |
| other | 95 | miscellaneous governing material |
| instructions | 90 | reporting instructions (what filers must report) |
| handbook | 72 | handbooks (e.g. BLS Handbook of Methods chapters) |
| manual | 72 | manuals (the `get_methodology` governing class) |
| comprehensive_revision | 38 | comprehensive-revision documents (e.g. NIPA comprehensive revisions) |
| release_note | 33 | release notes announcing changes |
| definitional_change | 26 | standalone definitional changes |
| index_methodology | 23 | index-construction methodology |
| benchmark | 13 | benchmark programs |

`get_methodology` (D05) treats `manual` + `handbook` as the governing class;
the other types serve as evidence documents and event citations.

## Flagship methodology manuals (public URLs)

The corpus's most-cited governing families, with the producers' canonical
public homes:

- **BEA NIPA Handbook** — *Concepts and Methods of the U.S. National Income
  and Product Accounts*: https://www.bea.gov/resources/methodologies/nipa-handbook
- **BEA methodologies index** (GDP, regional, I-O, personal income):
  https://www.bea.gov/resources/methodologies
- **BLS Handbook of Methods**: https://www.bls.gov/opub/hom/ — including the
  CPI chapter (https://www.bls.gov/opub/hom/cpi/) and CES chapter
  (https://www.bls.gov/opub/hom/ces/)
- **ALFRED** (real-time/vintage data, the target of the D13 vintage links):
  https://alfred.stlouisfed.org/ and **FRED**: https://fred.stlouisfed.org/

## International manuals — deliberately NOT in the served corpus

The internal research corpus also contains in-copyright international and
academic methodology material (e.g. the IMF *Balance of Payments Manual* and
the UN *System of National Accounts*). **None of it is served publicly**: the
public-only filter keeps exclusively US-Gov public-domain documents (17 U.S.C.
§105), which is why every producer above is a US federal agency.

For reference only (external, not part of the served corpus or this package's
provenance):

- IMF manuals (incl. BPM6): https://www.imf.org/en/Publications/Manuals-and-Guides
- UN SNA 2008: https://unstats.un.org/unsd/nationalaccount/sna2008.asp

## Source

- **Name**: US federal statistical agencies' published methodology documents
- **URL**: per-producer table above; catalogue at https://methodex.fyi/docs
- **License**: US-Gov public domain (17 U.S.C. §105) — works of the US federal
  government are not subject to copyright, hence servable verbatim
- **Retrieved**: rolling acquisition campaign; repo snapshot 2026-07; verified 2026-08-31
- **Format**: acquired PDFs → extracted text → entity records (acquisition is
  internal; the shipped artifact is the JSON state, see D01)

## Construction method

Documents were harvested from the producers' public sites, deduplicated
(md5-keyed), classified by producer/doc_type/edition, license-carved
(`US-Gov public domain` iff US federal producer AND US geography), and linked
into edition chains (`supersedes`/`superseded_by`, 169 linked documents in
this snapshot). Revision events extracted from them carry each document's md5
plus a page citation (see D03).

## Known issues

- Producer ids are not fully normalized (`FederalReserve` and `Fed`,
  several Census variants) — the table above uses the raw shipped ids, and
  the validator pins it to the state.
- The public layer therefore covers **US statistics only**; international
  methodology families exist internally but are not servable under the
  public-domain carve.

## Validation

`scripts/V01_validate.py` checks that the producer totals cited in this DPR's
table sum to the document count the shipped state actually serves (957).
