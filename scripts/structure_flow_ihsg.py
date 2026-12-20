"""Research only: causal structural entries, granular KSEI flow, 1% risk.
Do not deploy automatically. Prices must match point-in-time ownership.
"""
import json, gzip, math, re, os
from pathlib import Path
from itertools import product
import numpy as np
import pandas as pd
from weekly_signals import read_bars, step
from rs15_flow import load_flow
from rs15_archive import extend

LONG=os.getenv("RESEARCH_LONG")=="1"
ROOT=Path("research_archive" if LONG else "archive/trends")
idx=read_bars(json.loads((ROOT/"IHSG.json").read_text()))
if LONG:
    with gzip.open("research_flow.json.gz","rt") as f: hist=json.load(f)
else:
    hist=load_flow()
    extend(hist,idx.index)
with gzip.open("data/details.json.gz","rt") as f:
    details=json.load(f)
print("DATA_KEYS",[(k,type(v).__name__,len(v) if hasattr(v,"__len__") else None) for k,v in details.items()],flush=True)
print("DATE_COVERAGE",idx.index[0],idx.index[-1],min(d for a in hist.values() for d,v in a),max(d for a in hist.values() for d,v in a),len(hist),flush=True)
# Use complete calendar-month increments; one-month publication buffer.
def month(d): return d.year*12+d.month
def flow_table(t):
    rows={}
    for d,v in sorted(hist.get(t,[]),key=lambda x:x[0]):
        if len(v)==18 and min(v)>=0 and sum(v)>0:
            rows[month(pd.Timestamp(d))]=100*np.asarray(v,float)/sum(v)
    out={}
    # Individual local, separate local/foreign CP, IB, SC, MF, PF, IS.
    groups=[0,2,6,9,11,15,1,4,8,10,13,17]
    for m in sorted(rows):
        for n in (3,6):
            if not all(k in rows for k in range(m-n,m+1)): continue
            a=np.stack([rows[k] for k in range(m-n,m+1)])
            delta=np.diff(a,axis=0)
            ret=-delta[:,3]; inst=delta[:,groups]
            hits=(ret[:,None]>=.02)&(inst>=.02)
            counts=hits.sum(axis=0)
            total=inst.sum(axis=0)
            good=(counts>=math.ceil(n*2/3))&(total>=.10)&(ret.sum()>=.10)
            strict=good&(counts==n)
            # Proxy: prior 12-month retail build-up from historical minimum,
            # not a verified Wyckoff markup classification.
            older=[rows[k][3] for k in range(m-n-12,m-n+1) if k in rows]
            prior=a[0,3]-min(older) if len(older)>=9 else np.nan
            retrace=float(ret.sum()/prior) if prior>=.10 else np.nan
            score=float(max((counts/n+np.clip(total,0,5)/5)[good],default=0)+min(max(ret.sum(),0),5)/5)
            for name,passed in (("loose",good.any()),("strict",strict.any()),("retrace",good.any() and retrace>=.5)):
                out[m+2,n,name]=(bool(passed),score)
    return out

def indicators(q):
    c,h,l=q.c,q.h,q.l
    tr=pd.concat([h-l,(h-c.shift()).abs(),(l-c.shift()).abs()],axis=1).max(axis=1)
    atr=tr.ewm(alpha=.1,adjust=False,min_periods=10).mean()
    def e(n): return c.ewm(span=n,adjust=False,min_periods=n).mean()
    gain=c.diff().clip(lower=0).ewm(alpha=1/14,adjust=False).mean()
    loss=-c.diff().clip(upper=0).ewm(alpha=1/14,adjust=False).mean()
    rsi=100*gain/(gain+loss).replace(0,np.nan)
    mac=e(12)-e(26); mh=mac-mac.ewm(span=9,adjust=False).mean()
    stoch=100*(c-l.rolling(14).min())/(h.rolling(14).max()-l.rolling(14).min()).replace(0,np.nan)
    # Supertrend 10-period ATR, multiplier 3; known only at the close.
    mid=(h+l)/2; up=(mid+3*atr).to_numpy(); dn=(mid-3*atr).to_numpy()
    cc=c.to_numpy(); st=np.full(len(q),np.nan); trend=np.zeros(len(q),bool)
    for i in range(10,len(q)):
        if i>10:
            up[i]=min(up[i],up[i-1]) if cc[i-1]<=up[i-1] else up[i]
            dn[i]=max(dn[i],dn[i-1]) if cc[i-1]>=dn[i-1] else dn[i]
        trend[i]=(cc[i]>=dn[i]) if trend[i-1] else (cc[i]>up[i])
        st[i]=dn[i] if trend[i] else up[i]
    q=q.assign(atr=atr,rsi=rsi,mh=mh,stoch=stoch,supertrend=st,bull=trend,
              ema50=e(50),ema200=e(200),slope=e(200).pct_change(63),
              ret252=c.pct_change(252),ret63=c.pct_change(63),
              vol=(c*q.v).rolling(20).median(),mo=(rsi>rsi.shift())&(mh>mh.shift()),
              sto=stoch>stoch.shift(),green=c>q.o)
    # Confirm pivot only 5 sessions AFTER swing; pivot values never revise.
    q["pl"]=l.shift(5).where(l.shift(5)==l.rolling(11).min())
    q["ph"]=h.shift(5).where(h.shift(5)==h.rolling(11).max())
    q["prsi"]=rsi.shift(5); q["psto"]=stoch.shift(5)
    return q

days=idx.index[idx.index>=max(idx.index[253],pd.Timestamp("2016-12-19") if LONG else idx.index[253])]
gate=((idx.c.pct_change()>-.01)&(idx.c.pct_change(5)>-.05)&(idx.c.pct_change(21)>-.10)).to_dict()
# Market structure derived from confirmed daily pivots (10+10 days).
# Do not equate a sideways pattern with proven institutional accumulation.
def market_regimes(q):
    c=q.c; pl=q.l.shift(10).where(q.l.shift(10).eq(q.l.rolling(21).min()))
    ph=q.h.shift(10).where(q.h.shift(10).eq(q.h.rolling(21).max()))
    ema=c.ewm(span=200,adjust=False,min_periods=200).mean()
    slope=ema.pct_change(63)
    low=[]; high=[]; out={}; info={}
    for i,d in enumerate(q.index):
        if pd.notna(pl.iloc[i]) and (not low or i-low[-1][0]>10):
            low.append((i-10,float(pl.iloc[i])))
        if pd.notna(ph.iloc[i]) and (not high or i-high[-1][0]>10):
            high.append((i-10,float(ph.iloc[i])))
        label="unclear"; fib=None
        if len(low)>=2 and len(high)>=2 and i>=252:
            a,b=low[-2:]; x,y=high[-2:]
            p=float(c.iloc[i]); sl=float(slope.iloc[i])
            # A newly confirmed lower low, or close below latest confirmed
            # low, vetoes entry until a new stable structure is established.
            ll=b[1]<a[1]*.99 or p<b[1]*.99
            hh=y[1]>x[1]*1.005; hl=b[1]>=a[1]*.995
            lh=y[1]<x[1]*.99
            if ll or (lh and sl<-.02):
                label="markdown"
            else:
                # Latest confirmed impulse high; anchor is preceding low.
                prior=[z for z in low if z[0]<y[0]]
                if prior:
                    L=prior[-1][1]; H=y[1]
                    if H>L*1.025: fib=(H-p)/(H-L)
                if hh and hl and sl>=-.005 and fib is not None and .236<=fib<=.786:
                    label="bull_pullback"
                elif hl and abs(b[1]/a[1]-1)<=.04 and abs(y[1]/x[1]-1)<=.05 and abs(sl)<=.035 and b[1]*.99<=p<=max(x[1],y[1])*1.01:
                    label="range_accumulation"
                elif hh and hl and sl>=-.005:
                    label="bull_extension"
        out[d]=label
        info[d]=dict(regime=label,last_low=low[-1][1] if low else None,
                     prior_low=low[-2][1] if len(low)>1 else None,
                     last_high=high[-1][1] if high else None,
                     prior_high=high[-2][1] if len(high)>1 else None,
                     retrace=round(fib,4) if fib is not None else None)
    return out,info
regime,reginfo=market_regimes(idx)
print("REGIME_COUNTS",json.dumps(pd.Series({str(d.date()):regime[d] for d in days}).value_counts().to_dict()),flush=True)
print("LATEST_REGIME",str(idx.index[-1].date()),json.dumps(reginfo[idx.index[-1]]),flush=True)
# All profiles share point-in-time matched ownership sample and fee model.
# Pearson correlation on aligned daily log returns (not price levels).
# Require sufficient valid pairs; missing days do not create synthetic returns.
ir=np.log(idx.c).diff()
watch=[]
profiles=list(product(("up","range","both"),("reversal","divergence"),("none","loose3","strict3"),("fixed","half_st"),("none","c30","c50","c70"),("base","strict")))

plans={d:[] for d in days}; bars={}; matched=0; coverage={}
for path in sorted(ROOT.glob("*.json")):
    t=path.stem
    if t not in hist or not re.fullmatch("[A-Z0-9]{4}",t): continue
    q=read_bars(json.loads(path.read_text()))
    if len(q)<253: continue
    q=indicators(q)
    aligned=q.c.reindex(idx.index)
    sr=np.log(aligned).diff()
    c63=sr.rolling(63,min_periods=55).corr(ir).reindex(q.index)
    c126=sr.rolling(126,min_periods=110).corr(ir).reindex(q.index)
    q=q.assign(c63=c63,c126=c126)
    if q.index[-1]==idx.index[-1] and q.vol.iloc[-1]>=1e9 and np.isfinite(q.c63.iloc[-1]) and np.isfinite(q.c126.iloc[-1]):
        watch.append(dict(ticker=t,c63=round(float(q.c63.iloc[-1]),4),c126=round(float(q.c126.iloc[-1]),4),turnover=round(float(q.vol.iloc[-1]))))
    ft=flow_table(t)
    if not ft: continue
    matched+=1
    lows=[]; highs=[]
    cols=list(q.columns)
    for i,row in enumerate(q.itertuples()):
        d=row.Index
        if np.isfinite(row.pl) and (not lows or i-lows[-1][0]>5):
            lows.append((i,row.pl,row.prsi,row.psto))
        if np.isfinite(row.ph) and (not highs or i-highs[-1][0]>5):
            highs.append((i,row.ph))
        if i<252 or d not in plans or not gate.get(d,False) or not (row.v>0 and row.vol>=1e9 and row.c>=50 and row.atr/row.c<.12 and -.1<=row.ret252<=1.5 and row.ret63<.6 and row.slope>-.035 and row.c>=.82*row.ema200): continue
        f={}
        for name,n,typ in (("loose3",3,"loose"),("loose6",6,"loose"),("strict3",3,"strict"),("retrace3",3,"retrace")):
            v=ft.get((month(d),n,typ))
            if v and v[0]: f[name]=v[1]
        # Control uses the same matched 3-month ownership sample.
        if (month(d),3,"loose") not in ft: continue
        f["none"]=0.0
        f["corr63"]=float(row.c63)
        f["corr126"]=float(row.c126)
        recent=[a for a in lows if i-a[0]<=180]
        top=[a for a in highs if i-a[0]<=180]
        if len(recent)<2 or not top: continue
        levels=[]
        # Uptrend: confirmed higher structural low and impulse high after it.
        # Fib support zone .618-.786 retracement, stop 4 price ticks below anchor.
        if row.ret252>.08 and row.ema50>row.ema200 and row.slope>.01:
            hi, H=top[-1]
            before=[a for a in recent if a[0]<hi]
            if len(before)>=2:
                _,L,_,_=before[-1]
                width=H-L
                if L>=before[-2][1]*.99 and width>=.10*L and H<=1.8*L and H-.786*width<=row.c<=H-.382*width:
                    levels.append(("up",L,H+.272*width,H+.618*width))
        # Range: >=2 prior confirmed lows within 3% and >=2 prior highs.
        # Boundaries from swing clusters, NOT moving raw extrema.
        if abs(row.ret63)<.18 and abs(row.slope)<.045 and len(top)>=2:
            L0=recent[-1][1]; H0=top[-1][1]
            s=[a for a in recent if abs(a[1]/L0-1)<=.03]
            r=[a for a in top if abs(a[1]/H0-1)<=.05]
            if len(s)>=2 and len(r)>=2 and i-min(s[0][0],r[0][0])>=45:
                L=float(np.median([a[1] for a in s])); H=float(np.median([a[1] for a in r]))
                if .12*L<=H-L<=.55*L and L<=row.c<=L+.236*(H-L):
                    levels.append(("range",min(a[1] for a in s),H-.25*(H-L),H))
        for structure,L,tp1,tp2 in levels:
            # Tick buffer at actual historical support; adjusted history may
            # distort historic tick size (document in report).
            stop=L-4*step(L)
            if not 0.015<=(row.c-stop)/row.c<=.12 or tp2<=row.c: continue
            a,b=recent[-2:]
            div=(b[1]<=a[1]*1.015 and (b[2]>a[2]+2 if structure=="up" else b[3]>a[3]+3) and i-b[0]<=20)
            rev=bool(row.green and (row.mo if structure=="up" else row.sto))
            if not (div or rev): continue
            plans[d].append((t,structure,rev,div,stop,tp1,tp2,row.c,f))
    bars[t]={r.Index:(r.o,r.h,r.l,r.c,r.v,r.supertrend,r.bull) for r in q.itertuples()}
watch=sorted(watch,key=lambda x:min(x["c63"],x["c126"]),reverse=True)
print("WATCHLIST",json.dumps(watch[:30]),flush=True)
print("WATCH_COVERAGE",len(watch),sum(min(x["c63"],x["c126"])>=.5 for x in watch),sum(min(x["c63"],x["c126"])>=.7 for x in watch),flush=True)
print("MATCHED",matched,"sessions",len(days),str(days[0]),str(days[-1]),"candidate observations",sum(map(len,plans.values())),flush=True)

BUY=.0035+.002; SELL=.0045+.002; START=1e8
def portfolio(p,dates):
    structure,confirm,flow,exitmode,corr,gate_mode=p
    cash=START; pos={}; trades=[]; nav=START; peak=START; dd=0; daily=[]
    def close(t,price,day,qty=None):
        nonlocal cash
        z=pos[t]; qty=z["qty"] if qty is None else qty
        proceeds=qty*price*(1-SELL); cash+=proceeds
        z["proceeds"]+=proceeds; z["qty"]-=qty
        if z["qty"]==0:
            pnl=z["proceeds"]-z["cost"]
            trades.append((pnl,pnl/z["risk"],(day-z["start"]).days))
            del pos[t]
    for y,d in zip(dates,dates[1:]):
        old=len(trades); oldnav=nav
        # Opening gap risk, then timed liquidation.
        for t,z in list(pos.items()):
            b=bars[t].get(d)
            if b and b[4]>0 and (b[0]<=z["stop"] or z.get("exit_next",False) or (d-z["start"]).days>=365):
                close(t,b[0],d)
        equity=cash+sum(z["qty"]*z["last"]*(1-SELL) for z in pos.values())
        threshold={"none":-2,"c30":.3,"c50":.5,"c70":.7}[corr]
        candidates=[a for a in plans[y] if (structure=="both" or a[1]==structure) and a[2 if confirm=="reversal" else 3] and flow in a[-1]
            and (corr=="none" or min(a[-1]["corr63"],a[-1]["corr126"])>=threshold and np.isfinite(a[-1]["corr63"]) and np.isfinite(a[-1]["corr126"]))
            and (gate_mode=="base" or regime[y] in ("bull_pullback","range_accumulation"))]
        for t,_,_,_,stop,tp1,tp2,signal,f in sorted(candidates,key=lambda a:(a[-1][flow], -abs(a[7]-a[4])/a[7]),reverse=True):
            if t in pos or len(pos)>=6: continue
            b=bars[t].get(d)
            if not b or b[4]<=0: continue
            fill=b[0]
            if not .97*signal<=fill<=1.03*signal: continue
            risk=fill*(1+BUY)-stop*(1-SELL)
            target=tp2 if exitmode=="fixed" else tp1
            if not 0.015<=(fill-stop)/fill<=.12 or (target*(1-SELL)-fill*(1+BUY))/risk<2: continue
            qty=int(min(equity*.01/risk,cash/(fill*(1+BUY)),equity*.25/(fill*(1+BUY)))/100)*100
            if qty<200: continue
            cost=qty*fill*(1+BUY); cash-=cost
            pos[t]=dict(qty=qty,cost=cost,risk=qty*risk,stop=stop,target=target,last=fill,start=d,proceeds=0.,partial=False)
        for t,z in list(pos.items()):
            b=bars[t].get(d)
            if not b or b[4]<=0: continue
            o,h,l,c,v,st,bull=b
            # Worst-case order when both stop and TP touched on daily bar.
            if l<=z["stop"]: close(t,min(o,z["stop"]),d); continue
            if not z["partial"] and h>=z["target"]:
                if exitmode=="fixed": close(t,max(o,z["target"]),d); continue
                close(t,max(o,z["target"]),d,(z["qty"]//200)*100)
                z["partial"]=True
            if z["partial"] and np.isfinite(st):
                # Exit on next open on bearish flip (stop at close implies
                # next open even with positive gap via separate flag).
                if bull: z["stop"]=max(z["stop"],min(st,c))
                else: z["exit_next"]=True
            z["last"]=c
        # Mark close; next-day exit flags are consumed separately below.
        nav=cash+sum(z["qty"]*z["last"]*(1-SELL) for z in pos.values())
        peak=max(peak,nav); dd=min(dd,nav/peak-1)
        closed=trades[old:]; pn=[a[0] for a in closed]
        daily.append((nav/oldnav-1,sum(x>0 for x in pn),len(pn),sum(a[1] for a in closed if a[0]>0),sum(-a[1] for a in closed if a[0]<0),sum(a[0]<0 for a in closed)))
    a=np.asarray(trades).reshape(-1,3)
    win=a[a[:,0]>0,1]; loss=-a[a[:,0]<0,1]
    rr=float(win.mean()/loss.mean()) if len(win) and len(loss) else None
    result=dict(cagr=round(100*((nav/START)**(365.25/(dates[-1]-dates[0]).days)-1),2),
        wr=round(100*len(win)/len(a),2) if len(a) else None,rr=round(rr,2) if rr is not None else None,
        dd=round(100*dd,2),n=len(a),open=len(pos),hold=round(float(a[:,2].mean()),1) if len(a) else None,
        median=round(float(np.median(a[:,2])),1) if len(a) else None)
    return result,np.array(daily,float)

# Separate development and temporal holdout; selection only on development.
split=2022 if LONG else 2024
train=days[days.year<=split]; test=days[days.year>split]
def qualify(r): return r["n"]>=20 and r["cagr"]>=10 and r["wr"]>30 and r["rr"] is not None and r["rr"]>=2 and r["hold"]<=90
def score(r): return (qualify(r),r["n"]>=20,r["cagr"])
training=[]
for p in profiles:
    r,_=portfolio(p,train)
    training.append((p,r))
    print("TRAIN",json.dumps([p,r]),flush=True)
# Compare fixed ablation on a single predeclared stock setup; additionally
# choose best strict-gate high-correlation profiles only by train score.
# Prior years have been examined in previous research, so holdout is exploratory.
ablation=[z for z in training if z[0][:4]==("both","reversal","loose3","half_st") and z[0][4] in ("none","c30","c50")]
strict=[z for z in training if z[0][-1]=="strict" and z[0][-2]!="none"]
chosen=ablation+sorted(strict,key=lambda z:score(z[1]),reverse=True)[:6]
chosen=list(dict((p,(p,r)) for p,r in chosen).values())
print("TRAIN_PASS_COUNT",sum(qualify(r) for p,r in training),"TOTAL",len(training),flush=True)
# 100 paired block bootstrap paths on held-out returns; trade R values travel
# with closure counts. 21-session blocks, historical realized paths only.
rng=np.random.default_rng(20122026)
N=len(test)-1; block=21
pick=(rng.integers(0,N-block+1,size=(100,math.ceil(N/block),1))+np.arange(block)).reshape(100,-1)[:,:N]
def simulation(a):
    z=a[pick]; c=100*(np.prod(1+z[:,:,0],axis=1)**(365.25/(test[-1]-test[0]).days)-1)
    w=z[:,:,1].sum(1); n=z[:,:,2].sum(1); x=z[:,:,3].sum(1); l=z[:,:,4].sum(1); ln=z[:,:,5].sum(1)
    wr=np.divide(100*w,n,out=np.full(100,np.nan),where=n>0)
    rr=np.divide(x*ln,l*w,out=np.full(100,np.nan),where=(l*w)>0)
    def interval(v):
        v=v[np.isfinite(v)]
        return [round(float(k),2) for k in np.percentile(v,[5,50,95])] if len(v) else None
    return dict(cagr=interval(c),wr=interval(wr),rr=interval(rr),joint_pass=int(np.sum((c>=10)&(wr>30)&(rr>=2))),valid=int(np.isfinite(rr).sum()))
for p,tr in chosen:
    te,a=portfolio(p,test); full,_=portfolio(p,days)
    print("HOLDOUT",json.dumps(dict(profile=p,train=tr,test=te,full=full,bootstrap=simulation(a))),flush=True)
print("DONE_IHSG",flush=True)
