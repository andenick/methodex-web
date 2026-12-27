"""Exercise public snapshots and the actual web handlers without running servers."""

from collections import defaultdict
from datetime import date, timedelta
import json
import os
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "webapp")]
os.environ["METHODEX_PUBLIC_ONLY"] = "1"

import methodex_mcp as tool
from app.routers import api
from app.services import methodex_service as site
from fastapi import HTTPException

DAY = timedelta(days=1)


def end_of(value):
    """Independent reference for the recorded precision, with no guessed dates."""
    text = str(value).strip()
    if re.fullmatch(r"\d{4}", text):
        return date.fromisoformat(text + "-12-31")
    if re.fullmatch(r"\d{4}-\d{2}", text):
        # The first day of the next month minus one day, even in leap years.
        later = date.fromisoformat(text + "-01") + 31 * DAY
        return later.replace(day=1) - DAY
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):
        return date.fromisoformat(text)
    if re.fullmatch(r"\d{3}0s", text):
        return date(int(text[:4]) + 9, 12, 31)
    if re.fullmatch(r"\d{4}/\d{4}", text):
        return date(max(map(int, text.split("/"))), 12, 31)
    return None


def main():
    assert tool.PUBLIC_ONLY and all(tool._doc_is_public(d) for d in tool.DOCSL)
    histories = defaultdict(list)
    for row in tool.EVENTSL:
        day = end_of(row["effective_date"])
        if day:
            histories[row["statistic_id"]].append((day, row["event_id"]))
    entities = {row["statistic_id"] for row in tool.STATSL}
    assert len(entities) == 80 and len(tool.EVENTSL) == 392
    for sid in entities:
        history = json.loads(api.statistic_events(sid).body)
        assert history == tool.get_revision_history(sid), sid
        assert {event["event_id"] for event in history["events"]} == {
            row["event_id"] for row in tool.EVENTSL if row["statistic_id"] == sid
        }
    try:
        api.statistic_events("UNKNOWN.FIXTURE")
    except HTTPException as error:
        assert error.status_code == 404
    else:
        raise AssertionError("Unregistered statistic accepted")

    queries = changes = 0
    for sid, events in histories.items():
        for boundary, event_id in events:
            for delta in (-DAY, timedelta(), DAY):
                cutoff = boundary + delta
                result = tool.get_methodology(sid, cutoff.isoformat())
                assert result == site.get_methodology(sid, cutoff.isoformat())
                actual = result["methodology_changes_up_to_date"]
                expected = {uid for period, uid in events if period <= cutoff}
                assert len(actual) == len(expected)
                assert {e["event_id"] for e in actual} == expected, (event_id, cutoff)
                for doc in result["governing_documents_in_force"]:
                    assert end_of(doc["publication_date"]) <= cutoff
                queries += 1
            changes += 1
    assert changes == 380
    for invalid in ("", "bad", "2000-02-30", "1999-13"):
        try:
            tool.get_methodology("US.BLS.CPI_U", invalid)
        except ValueError:
            continue
        raise AssertionError("Invalid date accepted")
    sid = "US.BLS.CPI_U"
    a, b = "2000-01-15", "2000-10-31"
    diff = tool.diff_methodology(sid, a, b)["changes"]
    assert [r["effective_date"] for r in diff] == ["2000-04", "2000-07", "2000-10"]
    assert diff == tool.diff_methodology(sid, b, a)["changes"]
    print(
        len(entities),
        "entity histories,",
        changes,
        "dated records,",
        queries,
        "before/on/after comparisons, four rejected dates and a 404",
    )


if __name__ == "__main__":
    main()
