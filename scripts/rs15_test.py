"""Daily simulation, next session only. Uses the production candidate function."""
import json
import re
from pathlib import Path
import pandas as pd
from weekly_signals import read_bars, candidate, step, market
from rs15_flow import load_flow, flow

ROOT = Path("archive/trends")
hist = load_flow()
idx = read_bars(json.loads((ROOT/"IHSG.json").read_text()))
from rs15_archive import extend
extend(hist, idx.index)
first = min(d for rows in hist.values() for d, _ in rows)
days = idx.index[idx.index > idx.index[200]]
assert len(days)>40 and days[0] > idx.index[200]
print("KSEI", first, max(d for rows in hist.values() for d,_ in rows), len(hist),
      "sessions", len(days), days[0], days[-1], flush=True)
signals = {d: [] for d in days}
allowed = {d for d in days if market(idx.c.loc[:d])}
print("market allowed",len(allowed),flush=True)
bars = {}
for path in sorted(ROOT.glob("*.json")):
    t = path.stem
    if t == "IHSG" or not re.fullmatch("[A-Z0-9]{4}", t):
        continue
    q = read_bars(json.loads(path.read_text()))
    if len(q)<200:
        continue
    prev = q.c.shift()
    tr = pd.concat([q.h-q.l, (q.h-prev).abs(), (q.l-prev).abs()], axis=1).max(axis=1)
    q["trail"] = q.l.rolling(20).min()-.2*tr.rolling(14).mean()
    bars[t] = q.to_dict("index")
    # Exact necessary conditions, computed on trailing windows only.
    m = ((q.c.pct_change(63)-idx.c.pct_change(63).reindex(q.index)>=.15)
         & (q.c>=prev) & ((q.c*q.v).rolling(20).median()>=1e9)
         & (tr.rolling(5).mean().shift()<=.85*tr.rolling(20).mean().shift())
         & (q.c<q.h.shift().rolling(20).max()*.995))
    for d in q.index[m].intersection(days):
        if d in allowed and q.index.get_loc(d)>=199:
            s = candidate(t, q.loc[:d], idx.c.loc[:d])
            if s:
                signals[d].append(s)
assert len(bars)>=100
print("universe",len(bars),"signals",sum(map(len,signals.values())),flush=True)


def run(lag, rank):
    cash = capital = peak = 100_000_000
    positions = {}
    dd = trades = covered = seen = 0
    for yesterday, day in zip(days, days[1:]):
        equity = cash+sum(p["n"]*p["last"] for p in positions.values())
        plans = []
        for s in signals[yesterday]:
            f = flow(hist, s["ticker"], yesterday, lag)
            seen += 1
            covered += int(f is not None)
            plans.append((f[0] if f and rank else 0, s["rs_pp"], s))
        if idx.at[day,"o"] > .99*idx.at[yesterday,"c"]:
            for _, _, s in sorted(plans,key=lambda a:a[:2],reverse=True):
                t = s["ticker"]
                b = bars[t].get(day)
                if t in positions or len(positions)>=5 or not b or b["v"]<=0:
                    continue
                if b["o"]<.96*s["close"] or b["l"]>s["limit"]:
                    continue
                fill = min(b["o"],s["limit"])
                stop = s["stop"]
                if not .012 <= (fill-stop)/fill <= .16:
                    continue
                n = int(min(cash,equity/5)/(100*fill*1.0035))*100
                if n:
                    cash -= n*fill*1.0035
                    trades += 1
                    positions[t] = dict(n=n, last=fill, stop=stop, active=False,
                                        trigger=3*fill*1.0035/.9955-2*stop)
        for t,p in list(positions.items()):
            b = bars[t].get(day)
            if not b or b["v"]<=0:
                continue
            if b["l"] <= p["stop"]:
                cash += p["n"]*min(b["o"],p["stop"])*.9955
                del positions[t]
                continue
            p["last"] = b["c"]
            p["active"] |= b["c"] >= p["trigger"]
            if p["active"]:
                tick = step(b["trail"])
                p["stop"] = max(p["stop"],b["trail"]//tick*tick)
        nav = cash+sum(p["n"]*p["last"]*.9955 for p in positions.values())
        peak = max(peak,nav)
        dd = min(dd,nav/peak-1)
    growth = nav/capital
    print(f"RS15 lag={lag} rank={rank} scored={covered}/{seen} trades={trades} open={len(positions)} "
          f"return={growth-1:.3%} annualized={growth**(365.25/(days[-1]-days[0]).days)-1:.3%} DD={dd:.3%}")


run(20,False)
run(20,True)
run(30,True)
print("IHSG",idx.at[days[-1],"c"]/idx.at[days[0],"c"]-1)
