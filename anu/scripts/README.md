# Reproducing (i.e. validating) the Methodex anu package

Methodex has **no fetch/construct data scripts** — there is no data pipeline
to run. The one reproducible computation here is validating that this
documentation package agrees with the corpus state actually shipped in this
repo.

## Quick start

```bash
python anu/scripts/V01_validate.py
```

Stdlib only (no `pip install` needed). Exit code 0 = pass; non-zero prints
every failed check.

## What V01 checks

1. **Registry structure** — `series_registry.json` parses, is declared a
   documentation package, and carries exactly 13 tool entries `T01..T13`,
   each with required fields and a DPR file that names its tool.
2. **Tool surface** — the 13 registry tool names, in order, equal the
   `TOOLS` list in this repo's `src/methodex_mcp.py`.
3. **Corpus counts** — every figure in the registry's
   `corpus_snapshot_in_repo` equals what `methodex_status()` reports over
   `Technical/campaign/state/` under `METHODEX_PUBLIC_ONLY=1` (the hosted
   posture), including spans and the concept-vocabulary size.
4. **DPR tables** — the producer, doc-type, and event-type tables in the
   DPRs equal the shipped state's actual distributions, and the D15
   reconciliation table's repo column matches the status counts.
5. **Tool smoke tests** — the killer query, diff-vs-bounded-history window
   semantics, vintage URL construction, measures count, both timeline
   formats, semantic search, and citation resolution, all run against the
   shipped state.
6. **Hygiene** — no drive-letter paths, workspace references, or internal
   hosts anywhere under `anu/`, and every registry URL is `https` on a
   public host.

## What is reproducible vs what is not

| Step | Reproducible here? |
|---|---|
| The 13 tools' behavior | Yes — `src/methodex_mcp.py` + the shipped state run anywhere (`pip install mcp` to serve over MCP; tools are importable directly) |
| Corpus counts in the registry & DPRs | Yes — V01 pins them to the shipped state |
| The corpus acquisition/extraction campaign | No — internal research workspace; what ships is its public-domain output state |
| The live site's fresher corpus | No — the deployment leads this repo's snapshot (documented in D01/D15); `methodex_status()` at the live endpoint is the live authority |

## API keys

None. No tool performs network access at runtime; the only external service
referenced is ALFRED/FRED, via constructed public URLs (see
`dpr/D13_tool_get_vintage_data_dpr.md`).
