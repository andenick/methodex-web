# D13: `get_vintage_data` — Data Provenance Record

Registry entry: **T10**. Implementation:
`src/methodex_mcp.py::get_vintage_data`.

## What this covers

The methodology↔**data** bridge: for a statistic and an as-of date, returns
the FRED/ALFRED series pointer plus an ALFRED real-time URL pinned to the
vintage date — so the data *as it stood* on that date can be viewed next to
the *methodology that governed it* (from `get_methodology`, D05). **Returns
pointers/URLs only; performs no network fetch** (the deploy stays
offline-safe).

## Signature

`get_vintage_data(statistic_id: str, as_of_date=None)` → `{statistic_id,
series_id?, as_of_date, vintage_date, alfred_url, fred_url, note}` — or a
note-only response when no vintage series is mapped.

## Sources used

- **Statistic registry**: `data_vintage_source` on the statistics entities
  (e.g. `ALFRED:CPIAUCSL` for CPI-U, `ALFRED:GDPC1` for real GDP) — **17 of
  80 statistics** in this repo's snapshot carry one.
- **Event-level links**: `data_vintage_link` on events (180 in this
  snapshot) as the fallback binding.
- **External**: ALFRED (https://alfred.stlouisfed.org/) and FRED
  (https://fred.stlouisfed.org/), St. Louis Fed — real-time/vintage archive
  and series catalog. ALFRED/FRED terms apply to the external service; the
  tool only constructs URLs to it.

## Method

Read the statistic's `data_vintage_source`; fall back to the first
ALFRED-prefixed event link; construct the public URLs:
`https://alfred.stlouisfed.org/series?seid={series}&vintage_date={Y}-12-31`
(vintage pinned to the as-of year end) and
`https://fred.stlouisfed.org/series/{series}`. Statistics with no mapping
get an honest note, never a guessed series id.

## Limitations

- Pointers only — the tool never downloads or serves the vintage values
  (Methodex serves methodology; ALFRED serves data).
- Vintage binding coverage is 17/80 statistics in this snapshot.
- Vintage dates are year-granular (Dec 31 of the as-of year).

## Public links

- ALFRED: https://alfred.stlouisfed.org/
- FRED: https://fred.stlouisfed.org/

## Validation

`scripts/V01_validate.py` asserts at least one shipped statistic resolves to
a well-formed ALFRED URL and that the mapped-statistic count matches the
snapshot figure (17).
