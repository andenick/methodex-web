# D14: `get_methodology_timeline` — Data Provenance Record

Registry entry: **T11**. Implementation:
`src/methodex_mcp.py::get_methodology_timeline`.

## What this covers

Renders one statistic's full revision history (oldest → newest) as a
**markdown** bullet timeline or a **Mermaid** timeline diagram — with year,
event type, description, citation, and a ✓ verification marker on verified
events. Ready to drop into a paper, README, or site.

## Signature

`get_methodology_timeline(statistic_id: str, fmt: str = "markdown")` →
`{statistic_id, format, n_events, timeline|diagram}`

## Sources used

- `get_revision_history` (D06) over the events corpus (D03); statistics for
  the display name.

## Method

Unbounded history fetch, then template rendering: markdown emits one bullet
per event (`**year** · \`type\`✓ — description _(src: citation)_`); mermaid
emits a Mermaid `timeline` block (descriptions truncated at 70 chars,
colons/newlines escaped for Mermaid syntax).

## Limitations

- Mermaid output truncates long descriptions (70 chars) for diagram
  readability; markdown carries the full text.
- Same verification-coverage caveat as D06 (this repo's snapshot is
  pre-verification-pass; the ✓ markers appear only on the 15 verified
  events here, 585 on the live deployment).

## Public links

- Rendered timelines on the site:
  https://methodex.fyi/statistic/US.BLS.CPI_U
- Mermaid: https://mermaid.js.org/

## Validation

`scripts/V01_validate.py` renders both formats for a flagship statistic and
asserts non-empty output with matching event counts.
