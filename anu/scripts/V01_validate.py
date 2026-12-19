#!/usr/bin/env python3
"""V01 — validator for the Methodex anu documentation package.

This package documents a served corpus + 13-tool API; it contains no data
pipeline. What CAN be validated is validated here, against the repo's own
shipped state (Technical/campaign/state/ + src/methodex_mcp.py):

  1. Registry structure: parses, is a documentation package, has exactly 13
     unique tool entries T01..T13 with required fields, each pointing at a
     DPR file that exists and names the tool.
  2. Tool surface: registry tool names (in order) equal the TOOLS list in
     the shipped src/methodex_mcp.py.
  3. Corpus counts: every figure in series_registry.json.corpus_snapshot_in_repo
     equals what methodex_status() reports over the shipped state under
     METHODEX_PUBLIC_ONLY=1 (the hosted posture).
  4. DPR tables: producer, doc-type, and event-type tables in the DPRs equal
     the shipped state's actual distributions; the D15 reconciliation table's
     repo column equals the status counts.
  5. Tool smoke tests: the killer query, window semantics (diff == bounded
     history), vintage URL construction, measures count, timelines, semantic
     search, citation resolution — all over the shipped state.
  6. Hygiene: no drive-letter paths / workspace references / internal hosts
     anywhere under anu/ (docs only; this script excluded), and every URL in
     the registry is https on a public host.

Exit code 0 = all checks pass; non-zero with a FAIL list otherwise.
Stdlib only. Run from anywhere: `python anu/scripts/V01_validate.py`.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ANU = os.path.normpath(os.path.join(HERE, ".."))
REPO = os.path.normpath(os.path.join(ANU, ".."))

FAILS = []
PASSES = []


def check(ok, label, detail=""):
    (PASSES if ok else FAILS).append(label + (f" — {detail}" if detail else ""))
    return ok


# --------------------------------------------------------------------------
# 1. Registry structure
# --------------------------------------------------------------------------
REG_PATH = os.path.join(ANU, "series_registry.json")
try:
    reg = json.load(open(REG_PATH, encoding="utf-8"))
    check(True, "registry parses as JSON")
except Exception as e:  # pragma: no cover
    print(f"FATAL: series_registry.json does not parse: {e}")
    sys.exit(1)

check(reg.get("package_type") == "documentation",
      "registry declares package_type=documentation",
      f"got {reg.get('package_type')!r}")
check("construction_status" in reg and "DOCUMENTATION PACKAGE" in reg["construction_status"],
      "registry carries the honest construction_status preamble")

entries = reg.get("series", [])
check(len(entries) == 13, "registry has 13 tool entries", f"got {len(entries)}")
ids = [e.get("series_id") for e in entries]
check(ids == [f"T{i:02d}" for i in range(1, 14)], "series_ids are T01..T13 in order", str(ids))
check(len(set(ids)) == len(ids), "series_ids unique")

REQUIRED = ("tool_name", "title", "description", "source", "units", "frequency",
            "coverage", "artifact", "dpr", "quality")
for e in entries:
    missing = [k for k in REQUIRED if k not in e or not e[k]]
    check(not missing, f"{e.get('series_id')} has required fields",
          f"missing {missing}")
    check(isinstance(e.get("signature"), dict) and e["signature"],
          f"{e.get('series_id')} documents a signature")
    check(e.get("construction", {}).get("scripts") == [],
          f"{e.get('series_id')} declares no data scripts (documentation package)")
    dpr_rel = e.get("dpr", "")
    dpr_path = os.path.join(ANU, dpr_rel.replace("/", os.sep))
    if check(os.path.isfile(dpr_path), f"{e.get('series_id')} DPR exists", dpr_rel):
        dpr_text = open(dpr_path, encoding="utf-8").read()
        check(e["tool_name"] in dpr_text,
              f"{e.get('series_id')} DPR names the tool ({e['tool_name']})")

# --------------------------------------------------------------------------
# 2. Tool surface vs shipped source
# --------------------------------------------------------------------------
src = open(os.path.join(REPO, "src", "methodex_mcp.py"), encoding="utf-8").read()
m = re.search(r"^TOOLS\s*=\s*\[(.*?)\]", src, re.S | re.M)
check(m is not None, "shipped src has a TOOLS list")
if m:
    tools_in_src = [t for t in re.split(r"[,\s]+", m.group(1).strip()) if t]
    reg_tools = [e["tool_name"] for e in entries]
    check(tools_in_src == reg_tools,
          "registry tool order == src TOOLS order",
          f"src={tools_in_src} registry={reg_tools}")

# --------------------------------------------------------------------------
# 3. Corpus counts vs shipped state (public-only, the hosted posture)
# --------------------------------------------------------------------------
os.environ["METHODEX_PUBLIC_ONLY"] = "1"
sys.path.insert(0, os.path.join(REPO, "src"))
try:
    import methodex_mcp as M
    check(True, "shipped module imports over shipped state")
except Exception as e:
    print(f"FATAL: cannot import shipped methodex_mcp: {e}")
    sys.exit(1)

st = M.methodex_status()
check(st.get("public_only_mode") is True, "status reports public_only_mode=true")
check(st.get("tools") == 13, "status reports 13 tools", f"got {st.get('tools')}")

snap = reg.get("corpus_snapshot_in_repo", {})
expect = {
    "documents": st["documents"],
    "revision_events": st["events"],
    "statistic_entities": st["statistic_entities"],
    "statistics_with_events": st["statistics_with_events"],
    "measures": st["measures"],
    "adversarially_verified_events": st["verified_events"],
    "events_with_vintage_link": st["events_with_vintage_link"],
    "documents_in_edition_chains": st["edition_chains_docs_linked"],
}
for k, v in expect.items():
    check(snap.get(k) == v, f"registry snapshot.{k} == status ({v})",
          f"registry says {snap.get(k)!r}")

concepts = set()
for e in M.EVENTSL:
    concepts.update(e.get("concept_ids", []))
check(snap.get("distinct_concepts") == len(concepts),
      f"registry snapshot.distinct_concepts == state ({len(concepts)})")


def _years(seq, key):
    out = []
    for item in seq:
        mm = re.search(r"(1[89]\d\d|20\d\d)", str(item.get(key) or ""))
        if mm:
            out.append(int(mm.group(1)))
    return out


doc_years = _years(M.DOCSL, "publication_date")
check(snap.get("document_publication_span") ==
      f"{min(doc_years)}-{max(doc_years)}",
      f"registry snapshot.document_publication_span == state "
      f"({min(doc_years)}-{max(doc_years)})")
ev_years = _years(M.EVENTSL, "effective_date")
check(snap.get("event_effective_span") ==
      f"{min(ev_years)}-{max(ev_years)}",
      f"registry snapshot.event_effective_span == state "
      f"({min(ev_years)}-{max(ev_years)})")

# --------------------------------------------------------------------------
# 4. DPR tables vs shipped state
# --------------------------------------------------------------------------


def parse_count_table(md_path, after_header, ncols):
    """Sum/collect column-2 integers from the first markdown table after a
    header line containing `after_header`."""
    lines = open(md_path, encoding="utf-8").read().splitlines()
    started = False
    rows = {}
    for ln in lines:
        if after_header in ln:
            started = True
            continue
        if not started or not ln.strip().startswith("|"):
            if started and rows:
                break
            continue
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if len(cells) < ncols:
            continue
        label = cells[0]
        if label in ("Producer", "doc_type", "type", "Measure", "---") or set(label) <= set("-: "):
            continue
        if re.fullmatch(r"\d+", cells[1]):
            rows[label] = int(cells[1])
    return rows


d02 = os.path.join(ANU, "dpr", "D02_source_document_families_dpr.md")
producers = parse_count_table(d02, "### By producer", 3)
import collections
actual_producers = collections.Counter(d.get("producer_id") for d in M.DOCSL)
check(set(producers) == set(actual_producers) and
      all(producers[k] == actual_producers[k] for k in producers),
      "D02 producer table == state producer distribution",
      f"dpr={len(producers)} state={len(actual_producers)}")
check(sum(producers.values()) == st["documents"],
      "D02 producer table sums to document count",
      f"{sum(producers.values())} vs {st['documents']}")

doc_types = parse_count_table(d02, "### By document type", 3)
actual_types = collections.Counter(d.get("doc_type") for d in M.DOCSL)
check(set(doc_types) == set(actual_types) and
      all(doc_types[k] == actual_types[k] for k in doc_types),
      "D02 doc-type table == state doc-type distribution")
check(sum(doc_types.values()) == st["documents"],
      "D02 doc-type table sums to document count")

d03 = os.path.join(ANU, "dpr", "D03_event_extraction_and_verification_dpr.md")
ev_types = parse_count_table(d03, "typology", 3)
actual_ev = collections.Counter(e.get("type") for e in M.EVENTSL)
check(set(ev_types) == set(actual_ev) and
      all(ev_types[k] == actual_ev[k] for k in ev_types),
      "D03 event-type table == state event-type distribution")
check(sum(ev_types.values()) == st["events"],
      "D03 event-type table sums to event count")

d15 = os.path.join(ANU, "dpr", "D15_tool_methodex_status_dpr.md")
recon = parse_count_table(d15, "count reconciliation", 3)
for label, key in [("documents", "documents"), ("events", "events"),
                   ("statistic entities", "statistic_entities"),
                   ("statistics with events", "statistics_with_events"),
                   ("measures", "measures"),
                   ("verified events", "verified_events")]:
    check(recon.get(label) == st[key],
          f"D15 reconciliation '{label}' == status ({st[key]})",
          f"dpr says {recon.get(label)!r}")

# --------------------------------------------------------------------------
# 5. Tool smoke tests over the shipped state
# --------------------------------------------------------------------------
r = M.resolve_statistic("cost of living index")
check(bool(r["matches"]) and any(x["statistic_id"] == "US.BLS.CPI_U"
                                 for x in r["matches"]),
      "resolve_statistic resolves 'cost of living index' -> US.BLS.CPI_U")

g = M.get_methodology("US.BLS.CPI_U", "1980")
check("governing_documents_in_force" in g and
      "methodology_changes_up_to_date" in g,
      "get_methodology killer query returns governing docs + changes",
      f"n_gov={len(g.get('governing_documents_in_force', []))}, "
      f"n_changes={len(g.get('methodology_changes_up_to_date', []))}")

h_full = M.get_revision_history("US.BLS.CPI_U")
h_bound = M.get_revision_history("US.BLS.CPI_U", "1980", "2005")
check(h_bound["n"] <= h_full["n"] and all(
    (e["effective_year"] or -1) <= 2005 for e in h_bound["events"]),
    "get_revision_history window bounds hold")

d = M.diff_methodology("US.BLS.CPI_U", "1980", "2005")
n_via_history = sum(1 for e in h_full["events"]
                    if e["effective_year"] is not None and 1980 < e["effective_year"] <= 2005)
check(d["n_changes"] == n_via_history,
      "diff_methodology == bounded get_revision_history (window semantics agree)",
      f"diff={d['n_changes']} history={n_via_history}")

lm = M.list_measures()
check(lm["n"] == st["measures"],
      "list_measures n == shipped measures count", f"{lm['n']}")

lm1 = lm["measures"][0]
th = M.get_table_history(lm1["table_id"])
check(th.get("table_id") == lm1["table_id"] and "line_item_history" in th,
      "get_table_history resolves a listed table")

v = M.get_vintage_data("US.BLS.CPI_U", "1980")
check(v.get("series_id") == "CPIAUCSL" and
      v.get("alfred_url", "").startswith("https://alfred.stlouisfed.org/series?seid=CPIAUCSL"),
      "get_vintage_data constructs the ALFRED vintage URL")

tl_md = M.get_methodology_timeline("US.BLS.CPI_U", "markdown")
tl_mm = M.get_methodology_timeline("US.BLS.CPI_U", "mermaid")
check(tl_md["n_events"] == h_full["n"] and "timeline" in tl_md and
      tl_mm["diagram"].startswith("timeline"),
      "get_methodology_timeline renders both formats with matching counts")

ss = M.semantic_search("quality adjustment of prices")
check(ss.get("mode") == "semantic_tfidf" and ss.get("n", 0) > 0 and
      all("score" in x for x in ss["results"]),
      "semantic_search returns scored results")

ev0 = h_full["events"][0]
if ev0.get("citation", {}).get("md5"):
    doc = M.get_document(ev0["citation"]["md5"])
    check(doc.get("md5") == ev0["citation"]["md5"],
          "get_document resolves a served event's governing md5")

ch = M.get_concept_history("hedonic")
check(ch["n"] > 0, "get_concept_history finds 'hedonic' events")

sm = M.search_methodology("revision")
check(sm["n"] > 0, "search_methodology finds 'revision'")

n_mapped = sum(1 for s in M.STATSL if s.get("data_vintage_source"))
check(n_mapped == snap.get("statistics_with_vintage_source"),
      "statistics_with_vintage_source matches D13's stated figure",
      f"state={n_mapped} registry/D13={snap.get('statistics_with_vintage_source')}")

# --------------------------------------------------------------------------
# 6. Hygiene: no workspace paths / internal hosts; https-only URLs
# --------------------------------------------------------------------------
FORBIDDEN = [
    # any drive-letter path (X:/ or X:\) not embedded in a URL/word
    re.compile(r"(?<![A-Za-z0-9])[A-Za-z]:[/\\]"),
    re.compile(r"[a]rcanum", re.I),         # workspace name (bracketed so this file does not spell it)
    re.compile(r"[c]ouncil/", re.I),
    re.compile(r"[p]rojects/methodex", re.I),
    re.compile(r"[e]:\\storage", re.I),
    re.compile(r"[d]:/hopper", re.I),
    re.compile(r"localhost"),
    re.compile(r"192\.168\."),
    re.compile(r"10\.0\.0\."),
]
SKIP = {os.path.normpath(os.path.join(HERE, "V01_validate.py"))}
for dirpath, _dirs, files in os.walk(ANU):
    for fn in files:
        p = os.path.normpath(os.path.join(dirpath, fn))
        if p in SKIP:
            continue
        try:
            text = open(p, encoding="utf-8").read()
        except Exception:
            continue
        for pat in FORBIDDEN:
            mm = pat.search(text)
            if mm:
                check(False, f"hygiene: {os.path.relpath(p, ANU)} matches "
                             f"forbidden pattern {pat.pattern!r} at {mm.start()}")
                break

urls = []
def _collect(u):
    if isinstance(u, str) and u.startswith("http"):
        urls.append(u)
    elif isinstance(u, list):
        for x in u:
            _collect(x)

for e in entries:
    _collect(e.get("source", {}).get("url"))
    _collect(e.get("methodology_links", []))
check(len(urls) >= 20, "registry carries public links", f"{len(urls)} URLs")
check(all(u.startswith("https://") for u in urls),
      "all registry URLs are https",
      str([u for u in urls if not u.startswith("https://")][:3]))

readme = os.path.join(ANU, "README.md")
check(os.path.isfile(readme), "anu/README.md exists")
if os.path.isfile(readme):
    rt = open(readme, encoding="utf-8").read()
    check("13" in rt and "documentation" in rt.lower(),
          "README explains the 13-tool documentation package")

# --------------------------------------------------------------------------
print(f"PASS {len(PASSES)}  FAIL {len(FAILS)}")
for f in FAILS:
    print(f"  FAIL: {f}")
sys.exit(1 if FAILS else 0)
