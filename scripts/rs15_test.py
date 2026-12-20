"""Daily simulation, next session only. Uses the production candidate function."""
import json
import re
from pathlib import Path
import pandas as pd
from weekly_signals import read_bars, candidate, step, market, risk_off, ema
from rs15_flow import load_flow, flow, PROFILES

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
    q["below2"] = (q.c<ema(q.c,20)).rolling(2).sum().eq(2)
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


risk_days={d for d in days if risk_off(idx.c.loc[:d])}
scores={}
for d, ss in signals.items():
    for s in ss:
        t=s["ticker"]
        for profile in PROFILES:
            f=flow(hist,t,d,profile)
            scores[d,t,profile]=f[0] if f else None


def run(period, subset, profile, mode="rank", slippage=0):
    cash=capital=peak=100_000_000
    positions={}
    dd=trades=wins=closed=covered=seen=0
    risk_exits=0
    for yesterday,day in zip(subset, subset[1:]):
        equity=cash+sum(p["n"]*p["last"] for p in positions.values())
        # Confirmed exits at the next open, prioritizing an opening stop gap.
        for t,p in list(positions.items()):
            b=bars[t].get(day)
            prev=bars[t].get(yesterday)
            if not b or b["v"]<=0:
                continue
            if b["o"]<=p["stop"] or (yesterday in risk_days and prev and prev["below2"]):
                value=p["n"]*b["o"]*.9955*(1-slippage)
                cash+=value
                closed+=1
                wins+=value>p["cost"]
                risk_exits+=b["o"]>p["stop"]
                del positions[t]
        plans=[]
        for s in signals[yesterday]:
            f=scores.get((yesterday,s["ticker"],profile))
            seen+=1
            covered+=f is not None
            if mode=="positive" and (f is None or f<=0):
                continue
            plans.append((f if f is not None else 0,s["rs_pp"],s))
        if idx.at[day,"o"]>.99*idx.at[yesterday,"c"]:
            for _,_,s in sorted(plans,key=lambda a:a[:2],reverse=True):
                t=s["ticker"]
                b=bars[t].get(day)
                if t in positions or len(positions)>=5 or not b or not b["v"]>0:
                    continue
                if b["o"]<.96*s["close"] or b["l"]>s["limit"]:
                    continue
                fill=min(b["o"],s["limit"])*(1+slippage)
                stop=s["stop"]
                if not .012<=(fill-stop)/fill<=.16:
                    continue
                n=int(min(cash,equity/5)/(100*fill*1.0035))*100
                if n:
                    cost=n*fill*1.0035
                    cash-=cost
                    trades+=1
                    positions[t]=dict(n=n,last=fill,stop=stop,active=False,cost=cost,
                                      trigger=3*fill*1.0035/.9955-2*stop)
        for t,p in list(positions.items()):
            b=bars[t].get(day)
            if not b or not b["v"]>0:
                continue
            if b["l"]<=p["stop"]:
                value=p["n"]*min(b["o"],p["stop"])*.9955*(1-slippage)
                cash+=value
                closed+=1
                wins+=value>p["cost"]
                del positions[t]
                continue
            p["last"]=b["c"]
            p["active"] |= b["c"]>=p["trigger"]
            if p["active"]:
                tick=step(b["trail"])
                p["stop"]=max(p["stop"],b["trail"]//tick*tick)
        nav=cash+sum(p["n"]*p["last"]*.9955 for p in positions.values())
        peak=max(peak,nav)
        dd=min(dd,nav/peak-1)
    growth=nav/capital
    result=dict(period=period,profile=profile or "RS",mode=mode,slippage=slippage,
                cagr=round(100*(growth**(365.25/(subset[-1]-subset[0]).days)-1),3),
                dd=round(dd*100,3),winrate=round(100*wins/closed,2) if closed else None,
                trades=trades,closed=closed,open=len(positions),risk_exits=risk_exits,
                coverage=round(100*covered/seen,1) if seen else None)
    print("RESULT",json.dumps(result),flush=True)


for label,subset in [("full",days),("train",days[days.year<=2024]),
                      ("test2025",days[days.year==2025]),("test2026",days[days.year==2026])]:
    if len(subset)<30:
        continue
    run(label,subset,None)
    for profile in PROFILES:
        run(label,subset,profile)
    # Filtering is research only, not a production rule.
    for profile in ("retail3","consistent3","consistent6"):
        run(label,subset,profile,"positive")
    if label=="full":
        run(label,subset,None,slippage=.002)
        run(label,subset,"consistent3",slippage=.002)
    print("BENCHMARK",label,float(idx.at[subset[-1],"c"]/idx.at[subset[0],"c"]-1))
