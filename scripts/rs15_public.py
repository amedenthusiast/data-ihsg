"""Validate published public candidates without any private tracker access."""
import json
from pathlib import Path
from rs15_alert import now, today, daily, quotes, entry_ok, code
from idx_sessions import previous, session
from sfs275 import STRATEGY

feed=json.loads(Path("feed/signals.json").read_text())
if feed["strategy"]!=STRATEGY:
    raise ValueError("Expected SFS-275 feed")
print(STRATEGY,feed["session"],feed["coverage"],"signals",len(feed["signals"]))
if feed.get("status") == "STALE" and not feed["signals"] and not feed["market_open_for_signals"]:
    print("::warning::No fresh IHSG data. No entry alerts.")
    raise SystemExit(0)
assert min(feed["coverage"]["eligible"],feed["coverage"]["flow_covered"])>=100
idx=daily("IHSG")
prior=idx[idx.index.date<today]
if feed["market_open_for_signals"] and session(today) and 9<=now.hour<17 and not prior.empty:
    day=prior.index[-1].date()
    if str(day)==feed["session"] and day == previous(today):
        for s in feed["signals"]:
            t=s["ticker"]
            assert code.fullmatch(t) and s["flow"]["passed"]
            try:
                print(t,"opening eligible",entry_ok(s,quotes(t)))
            except Exception:
                print(t,"opening data unavailable")
