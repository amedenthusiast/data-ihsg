"""SFS-275 v1.1 Candidate A, daily close signals and next-session rules."""
import os
import json
import re
import sys
from pathlib import Path
from datetime import datetime
import numpy as np
import pandas as pd
from weekly_signals import read_bars, step, ZONE
from idx_sessions import completed, previous
from rs15_flow import load_flow

STRATEGY = "SFS-275-v1.1"
BUY = .0055
SELL = .0065
GROUPS = [0,2,6,9,11,15,1,4,8,10,13,17]
LABELS = ("Local CP","Local IB","Local SC","Foreign CP","Foreign IB","Foreign SC",
          "Local PF","Local MF","Local IS","Foreign PF","Foreign MF","Foreign IS")


def net3(rows, day):
    end = pd.Period(day, freq="M") - 2
    monthly = {}
    for d,v in sorted(rows, key=lambda r:r[0]):
        m = pd.Period(d, freq="M")
        if end-3 <= m <= end and len(v)==18 and min(v)>=0 and sum(v)>0:
            monthly[m] = 100*np.asarray(v,float)/sum(v)
    if len(monthly)!=4:
        return None
    delta = np.diff(np.stack([monthly[end-i] for i in (3,2,1,0)]),axis=0).sum(axis=0)
    retail = float(-delta[3])
    k = int(np.argmax(delta[GROUPS]))
    inst = float(delta[GROUPS[k]])
    return dict(period=str(end),retail=retail,institution=LABELS[k],increase=inst,
                score=min(max(retail,0),5)/5+min(max(inst,0),5)/5,
                passed=retail>=.1 and inst>=.1)


def indicators(q):
    c,h,l,v=q.c,q.h,q.l,q.v
    tr=pd.concat([h-l,(h-c.shift()).abs(),(l-c.shift()).abs()],axis=1).max(axis=1)
    atr=tr.ewm(alpha=.1,adjust=False,min_periods=10).mean()
    def e(n): return c.ewm(span=n,adjust=False,min_periods=n).mean()
    gain=c.diff().clip(lower=0).ewm(alpha=1/14,adjust=False).mean()
    loss=-c.diff().clip(upper=0).ewm(alpha=1/14,adjust=False).mean()
    rsi=100*gain/(gain+loss).replace(0,np.nan)
    mac=e(12)-e(26); mh=mac-mac.ewm(span=9,adjust=False).mean()
    stoch=100*(c-l.rolling(14).min())/(h.rolling(14).max()-l.rolling(14).min()).replace(0,np.nan)
    mid=(h+l)/2; cc=c.to_numpy()
    stcols={}
    for m,key in ((2.75,"st275"),):
        up=(mid+m*atr).to_numpy(); dn=(mid-m*atr).to_numpy()
        st=np.full(len(q),np.nan); trend=np.zeros(len(q),bool)
        for i in range(10,len(q)):
            if i>10:
                up[i]=min(up[i],up[i-1]) if cc[i-1]<=up[i-1] else up[i]
                dn[i]=max(dn[i],dn[i-1]) if cc[i-1]>=dn[i-1] else dn[i]
            trend[i]=(cc[i]>=dn[i]) if trend[i-1] else (cc[i]>up[i])
            st[i]=dn[i] if trend[i] else up[i]
        stcols[key]=st; stcols[key+"bull"]=trend
    q=q.assign(atr=atr,rsi=rsi,mh=mh,stoch=stoch,**stcols,
              ema50=e(50),ema200=e(200),slope=e(200).pct_change(63),
              ret252=c.pct_change(252),ret63=c.pct_change(63),
              vol=(c*q.v).rolling(20).median(),mo=(rsi>rsi.shift())&(mh>mh.shift()),
              sto=stoch>stoch.shift(),green=c>q.o)
    # Confirm pivot only 5 sessions AFTER swing; pivot values never revise.
    q["pl"]=l.shift(5).where(l.shift(5)==l.rolling(11).min())
    q["ph"]=h.shift(5).where(h.shift(5)==h.rolling(11).max())
    q["prsi"]=rsi.shift(5); q["psto"]=stoch.shift(5)
    q["vrel50"]=v/v.rolling(50).mean().replace(0,np.nan)
    return q


def market_structure(q):
    lo=q.l.shift(10).where(q.l.shift(10).eq(q.l.rolling(21).min()))
    hi=q.h.shift(10).where(q.h.shift(10).eq(q.h.rolling(21).max()))
    lows=[]; highs=[]; out={}
    for i,d in enumerate(q.index):
        if pd.notna(lo.iloc[i]) and (not lows or i-lows[-1][0]>10): lows.append((i,float(lo.iloc[i])))
        if pd.notna(hi.iloc[i]) and (not highs or i-highs[-1][0]>10): highs.append((i,float(hi.iloc[i])))
        support=bool(lows and q.c.iloc[i]>=lows[-1][1]*.99)
        markdown=(len(lows)>=2 and len(highs)>=2 and lows[-1][1]<lows[-2][1]*.99 and highs[-1][1]<highs[-2][1]*.99)
        out[d]={"break_veto":support,"markdown_veto":bool(support and len(lows)>=2 and len(highs)>=2 and not markdown), "support_ratio":float(q.c.iloc[i]/lows[-1][1]) if lows else np.nan,"non_markdown":bool(len(lows)>=2 and len(highs)>=2 and not markdown)}
    return out

def risk(price, stop):
    return price*(1+BUY)-stop*(1-SELL)


def activation(price, stop):
    return (price*(1+BUY)+risk(price,stop))/(1-SELL)


def valid_open(s, price):
    return (.97*s["close"]<=price<=1.03*s["close"] and
            .015<=(price-s["stop"])/price<=.12 and
            s["target"]*(1-SELL)-price*(1+BUY)>=2*risk(price,s["stop"]))


def candidate(t, bars, flow):
    if len(bars)<253 or not flow or not flow["passed"]:
        return None
    q=indicators(bars)
    r=q.iloc[-1]
    ret21=q.c.pct_change(21).iloc[-1]
    pace=(q.c.iloc[-22]/q.c.iloc[-85])**(1/3)-1
    if not (r.v>0 and r.c>=50 and r.ret252>.08 and r.ema50>r.ema200 and
            r.slope>.01 and r.ret63<.4 and r.atr/r.c<.12 and
            r.c>=.82*r.ema200 and r.vol>=1e9):
        return None
    if (ret21>.25 and ret21>2*max(.025,pace)) or ret21>.40:
        return None
    lows,highs=[],[]
    for i,row in enumerate(q.itertuples()):
        if np.isfinite(row.pl) and (not lows or i-lows[-1][0]>5):
            lows.append((i,row.pl,row.prsi))
        if np.isfinite(row.ph) and (not highs or i-highs[-1][0]>5):
            highs.append((i,row.ph))
    recent=[z for z in lows if i-z[0]<=180]
    if not highs or i-highs[-1][0]>180:
        return None
    hi,H=highs[-1]
    before=[z for z in recent if z[0]<hi]
    if len(before)<2:
        return None
    L=before[-1][1]
    width=H-L
    if L<before[-2][1]*.99 or width<.10*L:
        return None
    retr=(H-r.c)/width
    stop=L-4*step(L)
    if not (.5<=retr<=.786 and .015<=(r.c-stop)/r.c<=.12):
        return None
    x,y=recent[-2:]
    regular=y[1]<x[1] and y[2]>x[2]+2
    hidden=y[1]>x[1] and y[2]<x[2]-2
    pull=q.iloc[hi-4:i].vrel50.dropna()
    if i-y[0]>20 or not (regular or hidden) or len(pull)<3 or pull.mean()>=1:
        return None
    return dict(ticker=t,close=float(r.c),stop=float(stop),target=float(H+.618*width),
                fib=float(retr),divergence="regular" if regular else "hidden",flow=flow)


def exit_state(q,start,buy,stop,old,today):
    # New levels take effect after the close. Never lower a previously recorded stop.
    q=q[q.index.date<today]
    armed=False
    level=old
    if len(q)<11 or q.index[-1].date()<start:
        return level,False
    enriched=indicators(q)
    for b in enriched[enriched.index.date>=start].itertuples():
        armed=armed or b.h>=activation(buy,stop)
        if armed and np.isfinite(b.st275):
            if not b.st275bull:
                return level,True
            level=max(level,min(b.st275,b.c))
    return level,False


def main(root,output):
    now=datetime.now(ZONE)
    idx=read_bars(json.loads((root/"IHSG.json").read_text()))
    expected = completed(now)
    idx = idx[idx.index.date <= expected]
    if len(idx) < 253:
        raise ValueError("Insufficient IHSG history")
    day = idx.index[-1].date()
    if day != expected or idx.index[-2].date() != previous(expected):
        reason = f"IHSG incomplete: last two sessions {idx.index[-2].date()}, {day}; expected {previous(expected)}, {expected}"
        print("::warning::" + reason)
        if os.getenv("GITHUB_STEP_SUMMARY"):
            with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as out:
                out.write("### Buy screening paused\n" + reason + "\n")
        output.write_text(json.dumps(dict(strategy=STRATEGY, session=str(day),
            status="STALE", expected=str(expected), market_open_for_signals=False,
            coverage=dict(eligible=0, flow_covered=0), signals=[]), indent=2)+"\n")
        return
    allowed=bool(market_structure(idx)[idx.index[-1]]["markdown_veto"] and
                 idx.c.pct_change(5).iloc[-1]>-.05 and idx.c.pct_change(21).iloc[-1]>-.10)
    history=load_flow()
    counts=dict(eligible=0,stale=0,insufficient=0,invalid=0,flow_covered=0,flow_pass=0)
    signals=[]
    for path in sorted(root.glob("*.json")):
        t=path.stem
        if t=="IHSG" or not re.fullmatch("[A-Z0-9]{4}",t):
            continue
        try:
            obj=json.loads(path.read_text())
            if obj["ticker"]!=t:
                raise ValueError("ticker mismatch")
            q=read_bars(obj)
            q=q[q.index.date <= expected]
        except (ValueError,KeyError,TypeError,OverflowError):
            counts["invalid"]+=1
            continue
        if len(q)<253:
            counts["insufficient"]+=1
            continue
        if not q.index[-2:].equals(idx.index[-2:]):
            counts["stale"]+=1
            continue
        counts["eligible"]+=1
        f=net3(history.get(t,[]),day)
        if f:
            counts["flow_covered"]+=1
            if f["passed"]:
                counts["flow_pass"]+=1
                s=candidate(t,q,f)
                if s and allowed:
                    signals.append(s)
    print(STRATEGY,day,counts,"market gate",allowed,"signals",len(signals))
    if min(counts["eligible"],counts["flow_covered"])<100:
        raise ValueError("Inadequate price or monthly KSEI coverage")
    signals.sort(key=lambda s:(-s["flow"]["score"],1-s["stop"]/s["close"]))
    output.write_text(json.dumps(dict(strategy=STRATEGY,session=str(day),
        market_open_for_signals=allowed,coverage=counts,signals=signals),allow_nan=False,indent=2)+"\n")


if __name__=="__main__":
    main(Path(sys.argv[1]),Path(sys.argv[2]))
