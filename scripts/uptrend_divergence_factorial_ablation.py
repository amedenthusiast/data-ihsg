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
            for name,passed in (("loose",good.any()),("strict",strict.any()),("retrace",good.any() and retrace>=.5),("net",ret.sum()>=.10 and (total>=.10).any())):
                out[m+2,n,name]=(bool(passed),score if name!="net" else float(min(max(ret.sum(),0),5)/5+min(max(total.max(),0),5)/5))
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
    # Supertrend ATR(10), evaluate 2, 2.5 and 3 using same causal ATR.
    mid=(h+l)/2; cc=c.to_numpy()
    stcols={}
    for m,key in ((2.0,"st2"),(2.5,"st25"),(3.0,"st3")):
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
    q["vr"]=q.v/q.v.shift().rolling(20).median().replace(0,np.nan)
    q["vma50"]=q.v.rolling(50,min_periods=50).mean()
    q["vprior50"]=q.v.shift().rolling(50,min_periods=50).mean()
    q["vrel50"]=q.v/q.vma50.replace(0,np.nan)
    q["v3"]=q.v.shift().rolling(3).mean()
    q["v5"]=q.v.shift().rolling(5).mean()
    q["vlow5"]=(q.v<q.vma50).shift().rolling(5).sum()
    q["downclose"]=c<c.shift()
    q["dry"]=q.v.shift().rolling(5).mean()/q.v.shift().rolling(20).mean().replace(0,np.nan)
    q["clv"]=(c-l)/(h-l).replace(0,np.nan)
    mf=(2*c-h-l)/(h-l).replace(0,np.nan)
    q["cmf"]=(mf.fillna(0)*q.v).rolling(20).sum()/q.v.rolling(20).sum().replace(0,np.nan)
    return q

days=idx.index[idx.index>=max(idx.index[253],pd.Timestamp("2016-12-19") if LONG else idx.index[253])]
# Predeclare factorial comparison, then ablate one criterion at a time
# from both original and broadened references. Risk/sizing/price floor stay.
gates=pd.DataFrame({"market1":idx.c.pct_change()>-.01,
                    "market5":idx.c.pct_change(5)>-.05,
                    "market21":idx.c.pct_change(21)>-.10})
gates=gates.to_dict("index")
drops=("flow","volume","annual_up","ema_cross","ema_slope","higher_low",
       "impulse_min","impulse_cap","annual_cap","momentum_cap",
       "atr_cap","ema_floor","turnover","market1","market5","market21","projected_rr","open_gap")
# p = (divergence mode, fib lower retracement, volume gate, exit, dropped criterion)
profiles=list(product(("legacy","regular","hidden","either","none"),(.618,.5),(False,True),("fixed","st25"),("none",)))
# Strict one-at-a-time ablations from legacy original and regular-or-hidden broad,
# with volume on. Volume off and divergence none already in factorial.
for div,fib in (("legacy",.618),("either",.5)):
    for ex in ("fixed","st25"):
        for drop in drops:
            if drop=="volume": continue # predeclared factorial volume-off arm
            profiles.append((div,fib,True,ex,drop))
plans={d:[] for d in days}; bars={}; matched=0
for path in sorted(ROOT.glob("*.json")):
    t=path.stem
    if t not in hist or not re.fullmatch("[A-Z0-9]{4}",t): continue
    q=read_bars(json.loads(path.read_text()))
    if len(q)<253: continue
    q=indicators(q)
    ft=flow_table(t)
    if not ft: continue
    matched+=1
    lows=[]; highs=[]
    for i,row in enumerate(q.itertuples()):
        d=row.Index
        if np.isfinite(row.pl) and (not lows or i-lows[-1][0]>5):
            lows.append((i,row.pl,row.prsi,row.psto))
        if np.isfinite(row.ph) and (not highs or i-highs[-1][0]>5):
            highs.append((i,row.ph))
        if i<252 or d not in plans or not (row.v>0 and row.c>=50 and row.ret252>=-.1 and row.slope>-.035): continue
        if (month(d),3,"loose") not in ft: continue
        flow=ft.get((month(d),3,"net"),(False,0.))
        # All controls share the matched historical ownership universe.
        conditions={"annual_up":row.ret252>.08,"ema_cross":row.ema50>row.ema200,
                    "ema_slope":row.slope>.01,"annual_cap":row.ret252<=1.5,
                    "momentum_cap":row.ret63<.6,"atr_cap":row.atr/row.c<.12,
                    "ema_floor":row.c>=.82*row.ema200,"turnover":row.vol>=1e9,
                    **gates.get(d,{"market1":False,"market5":False,"market21":False}),
                    "flow":bool(flow[0])}
        failed={k for k,v in conditions.items() if not v}
        if len(failed)>1: continue
        recent=[z for z in lows if i-z[0]<=180]; top=[z for z in highs if i-z[0]<=180]
        if len(recent)<2 or not top: continue
        hi,H=top[-1]; before=[z for z in recent if z[0]<hi]
        if len(before)<2: continue
        _,L,_,_=before[-1]; width=H-L
        if not width>0: continue
        extra={"higher_low":L>=before[-2][1]*.99,"impulse_min":width>=.10*L,"impulse_cap":H<=1.8*L}
        failed.update(k for k,v in extra.items() if not v)
        if len(failed)>1: continue
        # Fib zone widened only for predeclared .5 arms.
        retr=(H-row.c)/width
        if not .5<=retr<=.786: continue
        tp1=H+.272*width; tp2=H+.618*width
        stop=L-4*step(L)
        if not .015<=(row.c-stop)/row.c<=.12 or tp2<=row.c: continue
        x,y=recent[-2:]
        recent_pivot=i-y[0]<=20
        legacy=bool(recent_pivot and y[1]<=x[1]*1.015 and y[2]>x[2]+2)
        regular=bool(recent_pivot and y[1]<x[1] and y[2]>x[2]+2)
        hidden=bool(recent_pivot and y[1]>x[1] and y[2]<x[2]-2)
        flags={"legacy":legacy,"regular":regular,"hidden":hidden,"either":regular or hidden,"none":True}
        # Pullback volume measured over completed candles from impulse pivot
        # to session before signal; allow expansion on signal day.
        pull=q.iloc[hi-5+1:i].vrel50.dropna()
        lowvol=bool(len(pull)>=3 and pull.mean()<1)
        f=dict(failed=failed,flags=flags,retr=retr,lowvol=lowvol,flow_score=flow[1] if flow[0] else 0.)
        plans[d].append((t,"up",False,legacy,stop,tp1,tp2,row.c,f))
    bars[t]={r.Index:(r.o,r.h,r.l,r.c,r.v,r.st2,r.st2bull,r.st25,r.st25bull,r.st3,r.st3bull) for r in q.itertuples()}
print("MATCHED",matched,"sessions",len(days),str(days[0]),str(days[-1]),"candidate observations",sum(map(len,plans.values())),flush=True)

BUY=.0035+.002; SELL=.0045+.002; START=1e8
def portfolio(p,dates):
    confirm,fib,volume,exitmode,drop=p
    cash=START; pos={}; trades=[]; nav=START; peak=START; dd=0; daily=[]; activations=0; entries=0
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
        candidates=[a for a in plans[y] if a[-1]["failed"]<={drop} and a[-1]["flags"][confirm] and a[-1]["retr"]>=fib and (not volume or a[-1]["lowvol"])]
        for t,_,_,_,stop,tp1,tp2,signal,f in sorted(candidates,key=lambda a:(a[-1]["flow_score"], -abs(a[7]-a[4])/a[7]),reverse=True):
            if t in pos or len(pos)>=6: continue
            b=bars[t].get(d)
            if not b or b[4]<=0: continue
            fill=b[0]
            if drop!="open_gap" and not .97*signal<=fill<=1.03*signal: continue
            risk=fill*(1+BUY)-stop*(1-SELL)
            target=tp2 # same entry projection >=2R for all arms; no fixed TP on trailing arms
            if not 0.015<=(fill-stop)/fill<=.12 or (drop!="projected_rr" and (target*(1-SELL)-fill*(1+BUY))/risk<2): continue
            if target<=fill: continue
            qty=int(min(equity*.01/risk,cash/(fill*(1+BUY)),equity*.25/(fill*(1+BUY)))/100)*100
            if qty<200: continue
            cost=qty*fill*(1+BUY); cash-=cost
            entries+=1
            pos[t]=dict(qty=qty,cost=cost,risk=qty*risk,stop=stop,target=target,last=fill,start=d,proceeds=0.,active=False,activation=(fill*(1+BUY)+risk)/(1-SELL))
        for t,z in list(pos.items()):
            b=bars[t].get(d)
            if not b or b[4]<=0: continue
            o,h,l,c,v=b[:5]
            # Conservative stop-first ordering if stop and trigger overlap.
            if l<=z["stop"]: close(t,min(o,z["stop"]),d); continue
            if exitmode=="fixed":
                if h>=z["target"]: close(t,max(o,z["target"]),d); continue
            else:
                if not z["active"] and h>=z["activation"]:
                    z["active"]=True
                    activations+=1
                if z["active"]:
                    k={"st2":5,"st25":7,"st3":9}[exitmode]
                    st,bull=b[k:k+2]
                    if np.isfinite(st):
                        # Only known at close; new stop is executable next day.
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
        dd=round(100*dd,2),n=len(a),entries=entries,activated=activations,open=len(pos),hold=round(float(a[:,2].mean()),1) if len(a) else None,
        median=round(float(np.median(a[:,2])),1) if len(a) else None)
    return result,np.array(daily,float)

# Separate development and temporal holdout; selection only on development.
split=2022 if LONG else 2024
train=days[days.year<=split]; test=days[days.year>split]
def qualify(r): return r["n"]>=20 and r["cagr"]>=10 and r["wr"]>30 and r["rr"] is not None and r["rr"]>=2 and r["hold"]<=90
def score(r): return (qualify(r),r["n"]>=20,r["cagr"])

# Evaluate all predeclared profiles, not only ones with favorable results.
# The same 100 sampled block indices are used across every profile and exit.
rng=np.random.default_rng(20122026)
N=len(test)-1; block=21
pick=(rng.integers(0,N-block+1,size=(100,math.ceil(N/block),1))+np.arange(block)).reshape(100,-1)[:,:N]
def simulate(a):
    z=a[pick]; c=100*(np.prod(1+z[:,:,0],axis=1)**(365.25/(test[-1]-test[0]).days)-1)
    w=z[:,:,1].sum(1); n=z[:,:,2].sum(1); x=z[:,:,3].sum(1); l=z[:,:,4].sum(1); ln=z[:,:,5].sum(1)
    wr=np.divide(100*w,n,out=np.full(100,np.nan),where=n>0)
    rr=np.divide(x*ln,l*w,out=np.full(100,np.nan),where=(l*w)>0)
    return c,wr,rr
def interval(v):
    v=v[np.isfinite(v)]
    return [round(float(k),2) for k in np.percentile(v,[5,50,95])] if len(v) else None

def delta_interval(x):
    return [round(float(k),2) for k in np.percentile(x,[2.5,50,97.5])]
results={}
for p in profiles:
    tr,_=portfolio(p,train); te,a=portfolio(p,test); full,_=portfolio(p,days)
    c,w,r=simulate(a); results[p]=(tr,te,full,c,w,r)
for p,(tr,te,full,c,w,r) in results.items():
    div,fib,vol,ex,drop=p
    ref=(div,fib,vol,ex,"none") if drop!="none" else ("regular",fib,vol,ex,"none")
    bc,bw,br=results[ref][3:]
    old=results[(div,.618,vol,ex,"none")][3:] if drop=="none" else (bc,bw,br)
    base=results[("legacy",.618,vol,ex,"none")][3:]
    ok=np.isfinite(w)&np.isfinite(bw)
    out=dict(profile=p,ref=ref,train=tr,test=te,full=full,bootstrap=dict(
        cagr=interval(c),wr=interval(w),rr=interval(r),
        mean_cagr=round(float(c.mean()),2),positive=int(np.sum(c>0)),
        joint_pass=int(np.sum((c>=10)&(w>30)&(r>=2))),
        beat_cagr=int(np.sum(c>bc)),beat_both=int(np.sum(ok&(c>bc)&(w>bw))),
        delta95=delta_interval(c-bc),delta_fib95=delta_interval(c-old[0]),
        delta_legacy95=delta_interval(c-base[0]),
        valid_rr=int(np.isfinite(r).sum())))
    print("RESULT",json.dumps(out),flush=True)
print("DONE_DIVERGENCE_ABLATION",len(results),"profiles",flush=True)
