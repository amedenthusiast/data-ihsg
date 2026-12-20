"""Daily simulation, next session only. Uses the production candidate function."""
import json
import re
from pathlib import Path
import pandas as pd
from weekly_signals import read_bars, candidate, step, market, risk_off, ema
from rs15_flow import load_flow, monthly_changes
import numpy as np
import math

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
profiles=("joint3","joint6","either","both","strict3","strict6")
joint={}

def evaluate(history,ticker,d,n,strict=False):
    result=monthly_changes(history,ticker,d,n)
    if result is None:
        return None
    _,delta=result
    # Retail ownership decreases AND active local ownership increases
    # simultaneously. 0.05 pp is the same directional threshold as RS15 flow.
    signs=[row[0]>=.05 and row[1]>=.05 for row in delta]
    totals=[sum(x[i] for x in delta) for i in (0,1)]
    count=sum(signs)
    passed=count>=(n if strict else math.ceil(n*2/3)) and min(totals)>=.05*n
    strength=count/n + min(totals)/n
    return passed,strength

for d, ss in signals.items():
    for s in ss:
        t=s["ticker"]
        a,b=evaluate(hist,t,d,3),evaluate(hist,t,d,6)
        joint[d,t,"joint3"]=a
        joint[d,t,"joint6"]=b
        joint[d,t,"strict3"]=evaluate(hist,t,d,3,True)
        joint[d,t,"strict6"]=evaluate(hist,t,d,6,True)
        qualified=[x for x in (a,b) if x and x[0]]
        joint[d,t,"either"]=(bool(qualified),max((x[1] for x in qualified),default=0)) if a or b else None
        joint[d,t,"both"]=(a[0] and b[0],(a[1]+b[1])/2) if a and b else None

def run(period, subset, profile, slippage=0):
    cash=capital=peak=100_000_000
    positions={}
    dd=trades=wins=closed=covered=seen=0
    risk_exits=0
    daily=[]
    prev_nav=capital
    for yesterday,day in zip(subset, subset[1:]):
        prev_wins,prev_closed=wins,closed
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
            pattern=joint.get((yesterday,s["ticker"],profile)) if profile else (True,0.0)
            seen+=1
            covered+=pattern is not None
            if pattern is None or not pattern[0]:
                continue
            plans.append((pattern[1],s["rs_pp"],s))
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
        daily.append((nav/prev_nav-1,wins-prev_wins,closed-prev_closed))
        prev_nav=nav
    growth=nav/capital
    result=dict(period=period,profile=profile or "RS",slippage=slippage,
                cagr=round(100*(growth**(365.25/(subset[-1]-subset[0]).days)-1),3),
                dd=round(dd*100,3),winrate=round(100*wins/closed,2) if closed else None,
                trades=trades,closed=closed,open=len(positions),risk_exits=risk_exits,
                coverage=round(100*covered/seen,1) if seen else None)
    print("OBSERVED",json.dumps(result),flush=True)
    return np.asarray(daily, dtype=float),result


# Paired moving-block bootstrap: each strategy uses exactly the same sampled
# session indices. Return, win and closure counts travel together. Blocks
# are drawn from observed daily portfolio P&L; no synthetic stock paths.
def bootstrap(series, periods, block=63, repetitions=1000):
    n=len(series[None])
    assert all(len(a)==n for a in series.values()) and n>block
    rng=np.random.default_rng(20261220)
    picks=np.concatenate([rng.integers(0,n-block+1,size=(repetitions,math.ceil(n/block),1))+np.arange(block)[None,None,:]],axis=0).reshape(repetitions,-1)[:,:n]
    results={}
    for key,a in series.items():
        r=a[picks,0]
        equity=np.cumprod(1+r,axis=1)
        peak=np.maximum.accumulate(np.concatenate([np.ones((repetitions,1)),equity],axis=1),axis=1)[:,1:]
        cagr=100*(equity[:,-1]**(365.25/periods)-1)
        dd=100*np.min(equity/peak-1,axis=1)
        wins=a[picks,1].sum(axis=1)
        closes=a[picks,2].sum(axis=1)
        win=np.divide(100*wins,closes,out=np.full(repetitions,np.nan),where=closes>0)
        results[key]=(cagr,dd,win)
    base=results[None]
    def interval(x):
        finite=x[np.isfinite(x)]
        return [round(float(z),2) for z in np.percentile(finite,[2.5,50,97.5])] if len(finite) else None
    for key,(c,dd,w) in results.items():
        valid=np.isfinite(w)&np.isfinite(base[2])
        detail=dict(profile=key or "RS",block=block,n=repetitions,cagr=interval(c),drawdown=interval(dd),
                    winrate=interval(w),cagr_delta=interval(c-base[0]),
                    winrate_delta=interval(w-base[2]),positive_pct=round(100*float(np.mean(c>0)),2),
                    beat_cagr_pct=round(100*float(np.mean(c>base[0])),2),
                    beat_both_pct=round(100*float(np.mean((c[valid]>base[0][valid])&(w[valid]>base[2][valid]))),2) if valid.any() else None,
                    valid_winrate=int(np.isfinite(w).sum()))
        print("BOOTSTRAP",json.dumps(detail),flush=True)

for label,subset in [("full",days),("train",days[days.year<=2024]),("test2025",days[days.year==2025]),("test2026",days[days.year==2026])]:
    if len(subset)<30:
        continue
    series={}
    for profile in (None,*profiles):
        a,r=run(label,subset,profile)
        series[profile]=a
    if label=="full":
        bootstrap(series,(subset[-1]-subset[0]).days)
        bootstrap(series,(subset[-1]-subset[0]).days,block=126)
        for p in (None,*profiles):
            run(label,subset,p,slippage=.002)
    print("BENCHMARK",label,float(idx.at[subset[-1],"c"]/idx.at[subset[0],"c"]-1))
