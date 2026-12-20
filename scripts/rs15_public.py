"""Intraday entry validation runs even without credentials, with no portfolio access."""
import json
from datetime import timedelta
from pathlib import Path
from rs15_alert import now, today, daily, quotes, entry_ok, code
from rs15_flow import flow, load_flow

feed = json.loads(Path("feed/signals.json").read_text())
print("RS15 session",feed["session"],"eligible",feed["coverage"]["eligible"])
assert feed["strategy"]=="WC-RS15-2D-v1" and feed["coverage"]["eligible"]>=100
history = load_flow()
idx = daily("IHSG")
assert len(history)>100 and len(idx)>200
if not feed["market_open_for_signals"]:
    print("IHSG gate closed. No entries.")
elif today.weekday()<5 and 9<=now.hour<17:
    expected = today-timedelta(days=3 if today.weekday()==0 else 1)
    if feed["session"]!=str(expected):
        print("Entry skipped: no expected completed session")
        raise SystemExit(0)
    market = quotes("IHSG")
    for s in feed["signals"]:
        t = s["ticker"]
        assert code.fullmatch(t) and s["rs_pp"]>=15
        bars = quotes(t)
        valid = entry_ok(s,market,bars,idx.c.loc[str(expected)])
        score = flow(history,t,expected)
        print(t,"valid",valid,"limit touched",min(b[2] for b in bars)<=s["limit"],
              "KSEI",score[1] if score else "N/A")
