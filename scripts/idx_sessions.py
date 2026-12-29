"""Jakarta sessions. Update for BEI amendments and each new exchange calendar."""
import datetime as dt
import json
import os
from collections import Counter
from pathlib import Path
from zoneinfo import ZoneInfo

ZONE = ZoneInfo("Asia/Jakarta")
# BEI year-end 2026 and 2027 calendar. Unknown holidays fail closed on missing prices.
CLOSED = set("""2026-12-24 2026-12-25 2026-12-31
2027-01-01 2027-01-05 2027-02-05 2027-03-08 2027-03-09 2027-03-10
2027-03-11 2027-03-12 2027-03-15 2027-03-25 2027-03-26 2027-05-06
2027-05-17 2027-05-18 2027-05-19 2027-05-20 2027-06-01 2027-08-17
2027-12-24 2027-12-31""".split())


def session(day):
    return day.weekday() < 5 and day.isoformat() not in CLOSED


def previous(day):
    day -= dt.timedelta(days=1)
    while not session(day):
        day -= dt.timedelta(days=1)
    return day


def completed(now):
    day = now.date()
    return day if session(day) and now.time() >= dt.time(16, 15) else previous(day)


def bar_date(row):
    return dt.datetime.fromtimestamp(row[0], ZONE).date()


def report(root, expected, universe=None):
    lines = [f"### Technical prices · expected session {expected} (WIB)",
             "| Source | Status | Latest candle | Current | Behind | Missing/invalid |",
             "| --- | --- | --- | ---: | ---: | ---: |"]
    for folder in sorted(root.iterdir()):
        if folder.name not in ("daily", "trends") or not folder.is_dir():
            continue
        codes = universe if universe is not None else {p.stem for p in folder.glob("*.json")} - {"IHSG"}
        groups = [(folder.name, codes)]
        if folder.name == "trends":
            groups.insert(0, ("IHSG", {"IHSG"}))
        for name, symbols in groups:
            dates = Counter()
            for symbol in symbols:
                try:
                    obj = json.loads((folder / (symbol + ".json")).read_text())
                    if obj["ticker"] == symbol:
                        dates[bar_date(obj["daily"][-1])] += 1
                except (OSError, ValueError, TypeError, KeyError, IndexError, OverflowError):
                    continue
            fresh = dates[expected]
            behind = sum(n for d, n in dates.items() if d < expected)
            missing = len(symbols) - fresh - behind
            state = "STALE" if not fresh else "PARTIAL" if behind or missing else "CURRENT"
            lines.append(f"| {name} | {state} | {max(dates, default='-')} | {fresh} | {behind} | {missing} |")
            if not fresh:
                print(f"::warning::{name}: no current prices for {expected}")
    if len(lines) == 3:
        raise ValueError("No technical archive directories")
    summary = "\n".join(lines) + "\n"
    print(summary)
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as out:
            out.write("\n" + summary)


def report_periods(site, dashboard, now):
    """Report data dates independently of download availability."""
    import gzip
    import re
    details = json.loads(gzip.decompress((site / "details.json.gz").read_bytes()))
    market = json.loads((site / "market.json").read_text(encoding="utf-8"))["rows"]
    sources = dashboard["sources"]
    periods = {
        "own5": sources.get("own5", {}).get("period"),
        "market": market[-1]["date"] if market else None,
        "own1": sources.get("own1", {}).get("period"),
        "types": sources.get("screen", {}).get("period"),
        "investor": details.get("periods"),
        "balance": details.get("balancePeriod"),
    }
    last_month = (now.date().replace(day=1) - dt.timedelta(days=1)).isoformat()[:7]
    last_close = completed(now).isoformat()
    lines = ["### Report periods (independent of download access)",
             "| Source | Frequency | Latest validated | Reference | Status |",
             "| --- | --- | --- | --- | --- |"]
    for name, period in periods.items():
        daily = name in ("own5", "market")
        ref = last_close if daily else last_month
        values = re.findall(r"\d{4}-\d{2}-\d{2}" if daily else r"\d{4}-\d{2}", str(period))
        latest = max(values, default="")
        state = "MISSING" if not latest else "CURRENT" if latest == ref else "AHEAD" if latest > ref else "BEHIND"
        cadence = "Trading day" if daily else "Monthly"
        lines.append(f"| {name} | {cadence} | {latest or '-'} | {ref} | {state} |")
    lines.append("Reference = last completed session or previous calendar month. Publication can lag.")
    summary = "\n".join(lines) + "\n"
    print(summary)
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as out:
            out.write("\n" + summary)
    return summary


if __name__ == "__main__":
    import sys
    import gzip
    dashboard = json.loads(gzip.decompress(Path(sys.argv[2]).read_bytes()))
    stocks = dashboard["screen"]
    report_periods(Path(sys.argv[2]).parent, dashboard, dt.datetime.now(ZONE))
    report(Path(sys.argv[1]), completed(dt.datetime.now(ZONE)),
           {r["code"] for r in stocks if len(r["code"]) == 4 and r["code"].isascii() and r["code"].isalnum()})
