"""After-close candidate scanner. No order execution or user identifiers."""
import json
import math
import re
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

ZONE = ZoneInfo("Asia/Jakarta")


def read_bars(doc):
    q = pd.DataFrame(doc["daily"], columns=["ts","o","h","l","c","v"])
    q.index = pd.to_datetime(q.pop("ts"), unit="s", utc=True).dt.tz_convert(ZONE).dt.tz_localize(None).dt.normalize()
    q = q.apply(pd.to_numeric, errors="coerce").sort_index()
    q = q[~q.index.duplicated(keep="last")]
    return q[np.isfinite(q).all(axis=1) & (q.l>0) & (q.l<=q[["o","c"]].min(axis=1))
             & (q.h>=q[["o","c"]].max(axis=1)) & (q.v>=0)]


def ema(c, n):
    return c.ewm(span=n, adjust=False, min_periods=n).mean()


def completed(c, freq, n):
    s = c.resample(freq).last().dropna()
    return bool((s > ema(s,n)).asof(c.index[-1])) if len(s)>=n else False


def risk_off(c):
    """Risk-off regime on completed IHSG daily closes."""
    if len(c)<201:
        raise ValueError("Insufficient IHSG history")
    below200 = c < c.rolling(200).mean()
    d, w = c.pct_change(), c.pct_change(5)
    return bool((below200.iloc[-2:].all()) or
                (c.iloc[-1]<c.rolling(50).mean().iloc[-1] and
                 (d.iloc[-1]<=-.02 or w.iloc[-1]<=-.05)) or d.iloc[-1]<=-.03)


def risk_exit(q, c):
    """Two consecutive stock closes below EMA20 while IHSG is risk-off."""
    if len(q)<21 or len(c)<201 or not q.index[-2:].equals(c.index[-2:]):
        return False
    return risk_off(c) and bool((q.c < ema(q.c,20)).iloc[-2:].all())


def market(c):
    if len(c)<201:
        raise ValueError("Insufficient IHSG history")
    d, w = c.pct_change().iloc[-1], c.pct_change(5).iloc[-1]
    return bool(not risk_off(c) and c.iloc[-1]>c.iloc[-200:].mean() and d>-.01 and w>-.03)


def step(price):
    return 1 if price<200 else 2 if price<500 else 5 if price<2000 else 10 if price<5000 else 25


def candidate(code, q, index):
    c,h,l,v=q.c,q.h,q.l,q.v
    price=c.iloc[-1]
    rs=c.pct_change(63).iloc[-1]-index.pct_change(63).iloc[-1]
    if not (rs>=.15 and v.iloc[-1]>0 and (c*v).iloc[-20:].median()>=1e9
            and price>ema(c,200).iloc[-1] and ema(c,50).iloc[-1]>ema(c,100).iloc[-1]
            and c.pct_change(126).iloc[-1]>0 and price>=c.iloc[-2]
            and price<h.iloc[-21:-1].max()*.995):
        return None
    if not (completed(c,"W-FRI",20) and completed(c,"ME",6)):
        return None
    e20=ema(c,20).iloc[-1]
    tr=pd.concat([h-l,(h-c.shift()).abs(),(l-c.shift()).abs()],axis=1).max(axis=1)
    atr=tr.iloc[-14:].mean()
    comp=tr.rolling(5).mean()/tr.rolling(20).mean().replace(0,np.nan)
    width=4*c.rolling(20).std(ddof=0)/c.rolling(20).mean()
    change=c.diff()
    gain=change.clip(lower=0).ewm(alpha=1/14,adjust=False,min_periods=14).mean()
    loss=(-change.clip(upper=0)).ewm(alpha=1/14,adjust=False,min_periods=14).mean()
    rsi=(100*gain/(gain+loss)).iloc[-1]
    if not (atr/price<.10 and comp.iloc[-2]<=.85
            and width.iloc[-2]<=width.iloc[-61:-1].median()*.93
            and e20>ema(c,50).iloc[-1] and .98*e20<=price<=1.08*e20 and 42<=rsi<=68):
        return None
    # Original weekly_contraction uses low15 for stop and low10 for limit.
    raw=min(price,l.iloc[-10:].min()+atr)
    floor=l.iloc[-15:].min()-.25*atr
    if not (.015<=(raw-floor)/raw<=.16):
        return None
    tick=step(price)
    limit=math.floor(raw/tick)*tick
    stop=math.floor(floor/tick)*tick
    if stop<50 or not .015<=(limit-stop)/limit<=.16:
        return None
    trigger=math.ceil(((3*limit*1.0035-2*stop*.9955)/.9955)/tick)*tick
    return dict(ticker=code,close=float(price),limit=limit,stop=stop,activate_2R=trigger,
                rs_pp=round(float(rs)*100,3),rsi=round(float(rsi),2),tick=tick,
                gap_ticks=round(float(price-limit)/tick,2))


def main(root, output):
    now=datetime.now(ZONE)
    index=read_bars(json.loads((root/"IHSG.json").read_text())).c
    day=index.index[-1].date()
    age=(now.date()-day).days
    if not 0<=age<=4 or (age==0 and now.hour<16):
        raise ValueError("Stale or unfinished index bar")
    allowed=market(index)
    matched=[]
    counts=dict(eligible=0, stale=0, insufficient=0, invalid=0)
    for path in sorted(root.glob("*.json")):
        if path.stem=="IHSG" or not re.fullmatch("[A-Z0-9]{4}",path.stem):
            continue
        try:
            obj=json.loads(path.read_text())
            if obj["ticker"]!=path.stem:
                raise ValueError("Ticker mismatch")
            q=read_bars(obj)
            if len(q)<200:
                counts["insufficient"]+=1
                continue
            if q.index[-1]!=index.index[-1]:
                counts["stale"]+=1
                continue
        except (ValueError,KeyError,TypeError,OverflowError):
            counts["invalid"]+=1
            continue
        counts["eligible"]+=1
        if allowed:
            row=candidate(path.stem,q,index)
            if row:
                matched.append(row)
    if counts["eligible"]<100:
        raise ValueError("Inadequate archive coverage")
    result=dict(strategy="WC-RS15-2D-v1",session=day.isoformat(),market_open_for_signals=allowed,
                risk_off=risk_off(index),coverage=counts,signals=sorted(matched,key=lambda x:-x["rs_pp"]))
    output.write_text(json.dumps(result,allow_nan=False,indent=2)+"\n")
    print(day,counts,"market gate",allowed,"signals",len(matched))


if __name__=="__main__":
    main(Path(sys.argv[1]),Path(sys.argv[2]))
