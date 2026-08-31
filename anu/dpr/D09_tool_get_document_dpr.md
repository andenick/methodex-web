# D09: `get_document` — Data Provenance Record

Registry entry: **T06**. Implementation:
`src/methodex_mcp.py::get_document`.

## What this covers

The citation target: retrieves one full methodology-document record — title,
producer, doc_type, edition, publication date, geography, and the complete
provenance block (source file, license) — keyed by the document's `md5`.
Every revision-event citation (D03) resolves to one of these records.

## Signature

`get_document(md5: str)` → document view, or `{error}` when the md5 is
unknown (unknown md5s cannot occur from served events — they arise only from
stale external references).

## Sources used

- Documents (`methodology_documents.json`) — the record itself and its
  provenance. The document families and their public homes: D02.

## Method

Dict lookup by md5 over the public-filtered store; returns the provenance
view (`md5`, `title`, `producer`, `doc_type`, `publication_date`,
`geography`, `provenance`).

## Limitations

- Returns metadata + provenance, not the document's full text (the site's
  doc catalogue links to the producer's public copy — D02's URL table).
- md5 keys are content hashes of the acquired files; they are stable within
  a snapshot but the acquire-side file may be re-harvested with a different
  byte layout in principle (not observed in practice).

## Public links

- Document catalogue UI: https://methodex.fyi/docs
- Documents CSV (same records): https://methodex.fyi/download/documents.csv

## Validation

`scripts/V01_validate.py` resolves a cited event's governing md5 through
this tool and asserts the returned record matches the citation's title.
