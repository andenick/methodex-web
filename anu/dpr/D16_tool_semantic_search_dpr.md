# D16: `semantic_search` — Data Provenance Record

Registry entry: **T13**. Implementation:
`src/methodex_mcp.py::semantic_search` (index builder `_build_sem_index`).

## What this covers

**Meaning-based search** over the corpus's text surface: TF-IDF cosine
ranking over revision-event descriptions (+ concept ids) and document titles.
Finds methodology relevant by meaning where `search_methodology` (D08)
requires a literal substring. Fully dependency-free: hand-built index, no
external model, no API, no weights — deterministic for a given corpus.

## Signature

`semantic_search(query: str, limit: int = 10, statistic_id=None)` →
`{query, mode: "semantic_tfidf", n, results: [{score, kind, ...view}]}`

## Sources used

- Events (descriptions + concept ids) and documents (titles) — D03, D02.

## Method

1. Tokenize: lowercase `[a-z0-9]+`, drop length ≤ 2 and a hand stoplist
   (~30 English function words).
2. Index: TF-IDF vectors — term frequency / doc length × log(N / (1 + df)),
   L2-normalized — over all events + documents; built once per process,
   lazily.
3. Score: cosine similarity between the query vector (same idf) and every
   indexed vector; keep score > 0; sort descending; attach full provenance
   views; apply the optional statistic scope; cap at `limit`.

## Limitations

- TF-IDF is lexical statistics, not embedding semantics: it ranks vocabulary
  overlap, so synonyms with disjoint vocabulary still miss (an honest bound
  of a dependency-free design — no external API is called by design).
- Short queries over common terms saturate scores; prefer distinctive terms.
- Scores are corpus-relative (not comparable across snapshots).

## Public links

- Explorer: https://methodex.fyi/explore

## Validation

`scripts/V01_validate.py` runs a fixed meaning-query and asserts scored,
provenance-carrying results with `mode: "semantic_tfidf"`.
