"""Build a dedicated, reproducible research archive; never replaces live data."""
import calendar, csv, gzip, io, json, re, time, zipfile, random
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
EXACT={"2015-01":"2015-01-30","2015-02":"2015-02-27","2015-03":"2015-03-31","2015-04":"2015-04-30","2015-05":"2015-05-29","2015-06":"2015-06-30","2015-07":"2015-07-31","2015-08":"2015-08-31","2015-09":"2015-09-30","2015-10":"2015-10-30","2015-11":"2015-11-30","2015-12":"2015-12-30","2016-01":"2016-01-29","2016-02":"2016-02-29","2016-03":"2016-03-31","2016-04":"2016-04-29","2016-05":"2016-05-31","2016-06":"2016-06-30","2016-07":"2016-07-29","2016-08":"2016-08-31","2016-09":"2016-09-30","2016-10":"2016-10-31","2016-11":"2016-11-30","2016-12":"2016-12-30","2017-01":"2017-01-31","2017-02":"2017-02-28","2017-03":"2017-03-31","2017-04":"2017-04-28","2017-05":"2017-05-31","2017-07":"2017-07-31","2017-08":"2017-08-31","2017-09":"2017-09-29","2017-10":"2017-10-31","2017-11":"2017-11-30","2017-12":"2017-12-29","2018-01":"2018-01-31","2018-02":"2018-02-28","2018-03":"2018-03-29","2018-04":"2018-04-30","2018-05":"2018-05-31","2018-06":"2018-06-29","2018-07":"2018-07-31","2018-08":"2018-08-31","2018-09":"2018-09-28","2018-10":"2018-10-31","2018-11":"2018-11-30","2018-12":"2018-12-28","2019-01":"2019-01-31","2019-02":"2019-02-28","2019-03":"2019-03-29","2019-04":"2019-04-30","2019-05":"2019-05-31","2019-06":"2019-06-28","2019-07":"2019-07-31","2019-08":"2019-08-30","2019-09":"2019-09-30","2019-10":"2019-10-31","2019-11":"2019-11-29","2019-12":"2019-12-30","2020-01":"2020-01-31","2020-02":"2020-02-28","2020-03":"2020-03-31","2020-04":"2020-04-30","2020-05":"2020-05-29","2020-06":"2020-06-30","2020-07":"2020-07-30","2020-08":"2020-08-31","2020-09":"2020-09-30","2020-10":"2020-10-27","2020-11":"2020-11-30","2020-12":"2020-12-30","2021-01":"2021-01-29","2021-02":"2021-02-26","2021-03":"2021-03-31","2021-04":"2021-04-30","2021-05":"2021-05-31","2021-06":"2021-06-30","2021-07":"2021-07-30","2021-08":"2021-08-31","2021-09":"2021-09-30","2021-10":"2021-10-29","2021-11":"2021-11-30","2021-12":"2021-12-30","2022-01":"2022-01-31","2022-02":"2022-02-25","2022-03":"2022-03-31","2022-04":"2022-04-28","2022-05":"2022-05-31","2022-06":"2022-06-30","2022-07":"2022-07-29","2022-08":"2022-08-31","2022-09":"2022-09-30","2022-10":"2022-10-31","2022-11":"2022-11-30","2022-12":"2022-12-30","2023-01":"2023-01-31","2023-02":"2023-02-28","2023-03":"2023-03-31","2023-04":"2023-04-28","2023-05":"2023-05-31","2023-06":"2023-06-27","2023-07":"2023-07-31","2023-08":"2023-08-31","2023-09":"2023-09-29","2023-10":"2023-10-31","2023-11":"2023-11-30","2023-12":"2023-12-29","2024-01":"2024-01-31","2024-02":"2024-02-29","2024-03":"2024-03-28","2024-04":"2024-04-30","2024-05":"2024-05-31","2024-06":"2024-06-28","2024-07":"2024-07-31","2024-08":"2024-08-30","2024-09":"2024-09-30","2024-10":"2024-10-31","2024-11":"2024-11-29","2024-12":"2024-12-30","2025-01":"2025-01-31","2025-02":"2025-02-28","2025-03":"2025-03-27","2025-04":"2025-04-30","2025-05":"2025-05-28","2025-06":"2025-06-30","2025-07":"2025-07-31","2025-08":"2025-08-29","2025-09":"2025-09-30","2025-10":"2025-10-31","2025-11":"2025-11-28"}
def fetch(ym):
    y,m=ym
    # Check preceding 8 calendar dates for the final exchange session.
    key=f"{y}-{m:02}"
    known=EXACT.get(key)
    candidates=[dt.date.fromisoformat(known)] if known else [dt.date(y,m,calendar.monthrange(y,m)[1])-dt.timedelta(days=k) for k in range(8)]
    for day in candidates*3:
        if day.weekday()>4: continue
        try:
            r=None
            for base in ("https://web.ksei.co.id/Download/","https://www.ksei.co.id/storage/download/"):
                try:
                    z0=requests.get(base+f"BalanceposEfek{day:%Y%m%d}.zip",headers={"User-Agent":"Mozilla/5.0"},timeout=8)
                    if z0.ok and zipfile.is_zipfile(io.BytesIO(z0.content)): r=z0; break
                except requests.RequestException: continue
            if r is None: continue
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
random.Random(12).shuffle(missing)
with ThreadPoolExecutor(max_workers=4) as pool:
    for ym,(d,data) in zip(missing,pool.map(fetch,missing)):
        print("MONTH",ym,d,len(data),flush=True)
        if d:
            for t,v in data.items(): hist.setdefault(t,[]).append((d,v))
with gzip.open("research_flow.json.gz","wt") as f: json.dump(hist,f)
covered={d[:7] for rows in hist.values() for d,v in rows}
print("FLOW_COVERAGE",len(covered),len(hist),flush=True)
print("MISSING_MONTHS",sorted(set(f"{y}-{m:02}" for y,m in dates)-covered),flush=True)
assert len(covered)>=138 and all(f"{y}-{m:02}" in covered for y in (2023,2024,2025) for m in range(1,13)), "KSEI incomplete; refuse backtest"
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
