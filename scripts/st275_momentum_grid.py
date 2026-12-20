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
    for m,key in ((2.25,"st225"),(2.5,"st25"),(2.75,"st275")):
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

# Causal IHSG pivot confirmation: 10 sessions after the actual swing.
# Breakout below confirmed support and paired lower high/low are separate.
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
market=market_structure(idx)
# Two preserved references: strongest fixed-TP low-volume holdout and
# strongest median bootstrap candidate from the previous experiment.

# Predeclared, local one-at-a-time variations. No combinations optimized
# using holdout results. Preserve both prior benchmark candidates.
# Frozen ST275; vary exactly one gate at a time. None = disabled.
BASE=("st275","either",.5,True,"st275","pace","markdown_veto",1.0,1.0)
defaults=dict(support=.01,week=.05,month=.10,impulse_min=.10,impulse_max=.80,momentum=.60,momentum_days=63,atr=.12)
configs={"st275":defaults.copy()}
def add(name,**kw):
    configs[name]=dict(defaults,**kw)
# Full factorial of requested momentum horizons/caps, with and
# without maximum impulse. No minimum impulse/risk/Fibonacci adjustment.
for cap in (.8,None):
    for horizon in (21,63,126):
        for pct in range(20,101,10):
            if cap==.8 and horizon==63 and pct==60: continue
            add(f"m{horizon}_{pct}_"+("cap80" if cap is not None else "nocap"),
                impulse_max=cap,momentum_days=horizon,momentum=pct/100)
    add("momentum_off_"+("cap80" if cap is not None else "nocap"),impulse_max=cap,momentum=None)
profiles=[(name,*BASE[1:]) for name in configs]
ADJUSTABLE={"market5","market21","impulse_min","impulse_cap","momentum_cap","atr_cap"}
ALLOWED=ADJUSTABLE|{"annual_cap","market1"}
def passes(f,c):
    if f["failed"]-ALLOWED or not f["non_markdown"]: return False
    if c["support"] is not None and not f["support_ratio"]>=1-c["support"]: return False
    if c["week"] is not None and not f["week"]>-c["week"]: return False
    if c["month"] is not None and not f["month"]>-c["month"]: return False
    if c["impulse_min"] is not None and not f["impulse"]>=c["impulse_min"]: return False
    if c["impulse_max"] is not None and not f["impulse"]<=c["impulse_max"]: return False
    if c["momentum"] is not None and not f["momentum"][c["momentum_days"]]<c["momentum"]: return False
    if c["atr"] is not None and not f["atr_ratio"]<c["atr"]: return False
    return True
# Use identical floating-point comparisons to original at baseline impulse bounds.
# For all profiles calculate original predicate at default threshold for exact replication.
def matches(f,c):
    if not passes(f,{**c,"impulse_min":None,"impulse_max":None}): return False
    if c["impulse_min"] is not None and not f["width"]>=c["impulse_min"]*f["L"]: return False
    if c["impulse_max"] is not None and not f["H"]<=(1+c["impulse_max"])*f["L"]: return False
    return True
index_week=idx.c.pct_change(5).to_dict()
index_month=idx.c.pct_change(21).to_dict()
plans={d:[] for d in days}; bars={}; matched=0
for path in sorted(ROOT.glob("*.json")):
    t=path.stem
    if t not in hist or not re.fullmatch("[A-Z0-9]{4}",t): continue
    q=read_bars(json.loads(path.read_text()))
    if len(q)<253: continue
    q=indicators(q)
    q["ret21"]=q.c.pct_change(21)
    q["ret126"]=q.c.pct_change(126)
    q["priorpace"]=(q.c.shift(21)/q.c.shift(84))**(1/3)-1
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
        if failed-ALLOWED: continue
        recent=[z for z in lows if i-z[0]<=180]; top=[z for z in highs if i-z[0]<=180]
        if len(recent)<2 or not top: continue
        hi,H=top[-1]; before=[z for z in recent if z[0]<hi]
        if len(before)<2: continue
        _,L,_,_=before[-1]; width=H-L
        if not width>0: continue
        extra={"higher_low":L>=before[-2][1]*.99,"impulse_min":width>=.10*L,"impulse_cap":H<=1.8*L}
        failed.update(k for k,v in extra.items() if not v)
        if failed-ALLOWED: continue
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
        # Parabolic proxy: unusually fast 21-session gain vs preceding 63-session pace.
        parabolic=(row.ret21>.25 and row.ret21>2*max(.025,row.priorpace)) or row.ret21>.40
        capflags={"annual150":row.ret252<=1.5,"none":True,"pace":not parabolic,"ret21cap":row.ret21<=.40}
        regimeflags={"daily":bool(gates[d]["market1"]),"none":True,**market[d]}
        f=dict(non_markdown=market[d]["non_markdown"],support_ratio=market[d]["support_ratio"],week=index_week[d],month=index_month[d],impulse=width/L,width=width,L=L,H=H,momentum={21:row.ret21,63:row.ret63,126:row.ret126},atr_ratio=row.atr/row.c,failed=failed,flags=flags,retr=retr,lowvol=lowvol,pull_ratio=float(pull.mean()) if len(pull)>=3 else np.nan,flow_score=flow[1] if flow[0] else 0.,caps=capflags,regimes=regimeflags)
        plans[d].append((t,"up",False,legacy,stop,tp1,tp2,row.c,f))
    bars[t]={r.Index:(r.o,r.h,r.l,r.c,r.v,r.st225,r.st225bull,r.st25,r.st25bull,r.st275,r.st275bull) for r in q.itertuples()}
print("MATCHED",matched,"sessions",len(days),str(days[0]),str(days[-1]),"candidate observations",sum(map(len,plans.values())),flush=True)
print("IMPULSE_DIAGNOSTIC",json.dumps(dict(max_impulse=max((a[-1]["impulse"] for day in plans.values() for a in day),default=None),above80=sum(a[-1]["impulse"]>.8 for day in plans.values() for a in day))),flush=True)

BUY=.0035+.002; SELL=.0045+.002; START=1e8
def portfolio(p,dates,schedule=None):
    ref,confirm,fib,volume,exitmode,cap,regime,activation_r,volcut=p
    drop="none"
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
        if schedule is not None:
            ref,confirm,fib,volume,exitmode,cap,regime,activation_r,volcut=schedule[d.year]
        old=len(trades); oldnav=nav
        # Opening gap risk, then timed liquidation.
        for t,z in list(pos.items()):
            b=bars[t].get(d)
            if b and b[4]>0 and (b[0]<=z["stop"] or z.get("exit_next",False) or (d-z["start"]).days>=365):
                close(t,b[0],d)
        equity=cash+sum(z["qty"]*z["last"]*(1-SELL) for z in pos.values())
        candidates=[a for a in plans[y] if matches(a[-1],configs[ref]) and a[-1]["caps"][cap] and a[-1]["flags"][confirm] and a[-1]["retr"]>=fib and (not volume or a[-1]["pull_ratio"]<volcut)]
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
            pos[t]=dict(qty=qty,cost=cost,risk=qty*risk,stop=stop,target=target,last=fill,start=d,proceeds=0.,active=False,exitmode=exitmode,activation=(fill*(1+BUY)+activation_r*risk)/(1-SELL))
        for t,z in list(pos.items()):
            b=bars[t].get(d)
            if not b or b[4]<=0: continue
            o,h,l,c,v=b[:5]
            # Conservative stop-first ordering if stop and trigger overlap.
            if l<=z["stop"]: close(t,min(o,z["stop"]),d); continue
            if z["exitmode"]=="fixed":
                if h>=z["target"]: close(t,max(o,z["target"]),d); continue
            else:
                if not z["active"] and h>=z["activation"]:
                    z["active"]=True
                    activations+=1
                if z["active"]:
                    k={"st225":5,"st25":7,"st275":9}[z["exitmode"]]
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


# Historical comparator and previously examined holdout.
train=days[days.year<=2022]; test=days[days.year>=2023]
def summary(x):
    x=x[np.isfinite(x)]
    return [round(float(v),2) for v in np.percentile(x,[5,50,95])] if len(x) else None
def delta95(x): return [round(float(v),2) for v in np.percentile(x,[2.5,50,97.5])]
def picksets(n,block,seed):
    rng=np.random.default_rng(seed)
    return (rng.integers(0,n-block+1,size=(1000,math.ceil(n/block),1))+np.arange(block)).reshape(1000,-1)[:,:n]
def sim(a,dates,pick):
    z=a[pick]; c=100*(np.prod(1+z[:,:,0],axis=1)**(365.25/(dates[-1]-dates[0]).days)-1)
    w=z[:,:,1].sum(1); n=z[:,:,2].sum(1); x=z[:,:,3].sum(1); l=z[:,:,4].sum(1); ln=z[:,:,5].sum(1)
    wr=np.divide(100*w,n,out=np.full(len(pick),np.nan),where=n>0)
    rr=np.divide(x*ln,l*w,out=np.full(len(pick),np.nan),where=(l*w)>0)
    return c,wr,rr
def report_boot(a,baseline,dates,block,seed):
    picks=picksets(len(a),block,seed)
    c,w,r=sim(a,dates,picks); bc,bw,br=sim(baseline,dates,picks)
    return dict(block=block,n=len(picks),first100_cagr=summary(c[:100]),cagr=summary(c),wr=summary(w),rr=summary(r),
        mean_cagr=round(float(c.mean()),2),positive=int(np.sum(c>0)),
        joint_pass=int(np.sum((c>=10)&(w>30)&(r>=2))),
        beat_cagr=int(np.sum(c>bc)),delta95=delta95(c-bc),valid_rr=int(np.isfinite(r).sum()))
# Full-history and holdout paired resampling; annual performance uses
# continuous full-history portfolio (not independent per-year resets).
res={}
for p in profiles:
    tr,_=portfolio(p,train); te,a=portfolio(p,test); full,b=portfolio(p,days)
    res[p[0]]=(p,tr,te,full,a,b)
    print("REPLAY",p[0],full,flush=True)
base=res["st275"]
for k,v in {"cagr":5.14,"wr":34.59,"rr":3.33,"dd":-20.69,"n":133}.items():
    assert base[3][k]==v, ("frozen comparator mismatch",k,base[3][k],v)
for k,v in {"cagr":12.26,"wr":35.59,"rr":4.6,"n":59}.items():
    assert base[2][k]==v, ("frozen holdout mismatch",k,base[2][k],v)
# Reuse paired bootstrap only for identical full daily return/trade arrays.
import hashlib
boot_cache={}
def bootstrap_cached(z,compare,dates,period):
    key=(period,hashlib.sha256(z.tobytes()).hexdigest())
    if key not in boot_cache:
        boot_cache[key]=[report_boot(z,compare,dates,k,20122026 if k==21 else 20122026+k) for k in (21,63,126)]
    return boot_cache[key]
for name,(p,tr,te,full,a,b) in res.items():
    annual={}
    for y in sorted(set(d.year for d in days[1:])):
        ix=np.array([d.year==y for d in days[1:]])
        annual[y]=round(100*(np.prod(1+b[ix,0])-1),2)
    # Non-overlapping periods use actual continuous NAV from start of chosen year.
    print("RESULT",json.dumps(dict(name=name,config=configs[name],train=tr,test=te,full=full,annual=annual,
        holdout_boot=bootstrap_cached(a,base[4],test,"holdout"),
        full_boot=bootstrap_cached(b,base[5],days,"full"))),flush=True)
# Training-only eligibility rules; report independently of later outcomes.
eligible=[x for x in res.values() if x[0]!=BASE and x[1]["n"]>=20 and x[1]["cagr"]>=base[1]["cagr"]+.25 and x[1]["wr"] is not None and x[1]["wr"]>30 and x[1]["rr"] is not None and x[1]["rr"]>=2 and x[1]["dd"]>=base[1]["dd"] and x[1]["hold"]<=90]
print("TRAIN_ELIGIBLE",json.dumps([{"name":x[0][0],"train":x[1]} for x in sorted(eligible,key=lambda x:x[1]["cagr"],reverse=True)]),flush=True)
print("DONE_MOMENTUM_1000",len(profiles),flush=True)
