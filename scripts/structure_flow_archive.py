"""Build a dedicated, reproducible research archive; never replaces live data."""
import calendar, csv, gzip, io, json, re, time, zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import datetime as dt
import pandas as pd
import requests
import yfinance as yf
from rs15_flow import load_flow

hist=load_flow()
START="2015-01-01"; END="2026-12-19"
dates=[(y,m) for y in range(2015,2027) for m in range(1,13) if (y,m)<=(2026,11)]
def fetch(ym):
    y,m=ym
    # Check preceding 8 calendar dates for the final exchange session.
    for k in range(8):
        day=dt.date(y,m,calendar.monthrange(y,m)[1])-dt.timedelta(days=k)
        if day.weekday()>4: continue
        try:
            url=f"https://web.ksei.co.id/Download/BalanceposEfek{day:%Y%m%d}.zip"
            r=requests.get(url,headers={"User-Agent":"Mozilla/5.0"},timeout=8)
            if not r.ok or not zipfile.is_zipfile(io.BytesIO(r.content)): continue
            z=zipfile.ZipFile(io.BytesIO(r.content))
            fn=next(x for x in z.infolist() if x.filename.lower().endswith(".txt") and x.file_size<30_000_000)
            rr=csv.DictReader(io.StringIO(z.read(fn).decode("utf-8-sig","replace")),delimiter="|")
            data={}
            for row in rr:
                if row.get("Type")=="EQUITY":
                    try:
                        v=[int(row[o+" "+k].replace(",","") or 0) for o in ("Local","Foreign") for k in "CP PF IB ID MF OT SC FD IS".split()]
                        if min(v)>=0 and sum(v)>0: data[row["Code"].strip()]=v
                    except (ValueError,KeyError): continue
            if len(data)>=250: return day.isoformat(),data
        except Exception: continue
    return None,{}
existing={d[:7] for rows in hist.values() for d,v in rows}
missing=[a for a in dates if f"{a[0]}-{a[1]:02}" not in existing]
with ThreadPoolExecutor(max_workers=6) as pool:
    for ym,(d,data) in zip(missing,pool.map(fetch,missing)):
        print("MONTH",ym,d,len(data),flush=True)
        if d:
            for t,v in data.items(): hist.setdefault(t,[]).append((d,v))
with gzip.open("research_flow.json.gz","wt") as f: json.dump(hist,f)
print("FLOW_COVERAGE",len({d[:7] for rows in hist.values() for d,v in rows}),len(hist),flush=True)
out=Path("research_archive"); out.mkdir(exist_ok=True)
# Split-adjusted Yahoo OHLC (not dividend adjusted); identical source across
# full period, no splicing. Some historical delisted symbols may be missing.
def save(t,q):
    if q is None or q.empty: return False
    q=q[["Open","High","Low","Close","Volume"]].dropna()
    if len(q)<253: return False
    if q.index.tz is None: q.index=q.index.tz_localize("Asia/Jakarta")
    rows=[[int(d.timestamp()),*map(float,values)] for d,values in zip(q.index,q.to_numpy())]
    (out/f"{t}.json").write_text(json.dumps({"ticker":t,"daily":rows}))
    return True
idx=yf.Ticker("^JKSE").history(start=START,end=END,auto_adjust=False)
assert save("IHSG",idx),"No index from Yahoo"
# Restrict universe only by having historical KSEI observations; absent/dead
# tickers are reported rather than silently interpreted as zero return.
symbols=sorted(t for t,v in hist.items() if re.fullmatch("[A-Z0-9]{4}",t) and len(v)>=4)
ok=[]; failed=[]
for i in range(0,len(symbols),35):
    batch=symbols[i:i+35]
    try:
        d=yf.download([t+".JK" for t in batch],start=START,end=END,auto_adjust=False,group_by="ticker",threads=5,progress=False,timeout=15)
        for t in batch:
            try:
                if save(t,d[t+".JK"]): ok.append(t)
                else: failed.append(t)
            except (KeyError,ValueError): failed.append(t)
    except Exception as exc:
        print("BATCH_ERROR",str(exc)[:150],flush=True)
        failed.extend(batch)
    print("PRICE_BATCH",i,len(ok),len(failed),flush=True)
    time.sleep(.35)
print("PRICE_COVERAGE",len(ok),len(symbols), "missing",",".join(failed),flush=True)
assert len(ok)>=300, "Price archive too incomplete"
