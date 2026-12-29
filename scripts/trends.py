"""Collect daily history and instrument links. Keep providers separate."""
import csv, datetime as dt, io, json, math, re, time
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import quote
from urllib.error import HTTPError
from zoneinfo import ZoneInfo

from idx_sessions import completed, bar_date, report, previous
zone = ZoneInfo("Asia/Jakarta")
target = completed(dt.datetime.now(zone))
root = Path("archive/trends")

blocked = set()

def get(url, provider):
    if provider in blocked:
        return ""
    try:
        req = Request(url, headers={"User-Agent":"Data-IHSG/1.0 (+https://amedenthusiast.github.io/data-ihsg/)"})
        with urlopen(req, timeout=9) as r:
            return r.read(4000000).decode("utf-8")
    except HTTPError as e:
        if e.code in (401,403,429):
            blocked.add(provider)
            print(f"::warning::{provider} HTTP {e.code}. No further calls this run.")
        raise

def history(code, period="5y"):
    symbol = "^JKSE" if code=="IHSG" else code+".JK"
    url = "https://query1.finance.yahoo.com/v8/finance/chart/"+quote(symbol)+"?interval=1d&range="+period
    chart = json.loads(get(url,"Yahoo"))["chart"]["result"][0]
    meta = chart["meta"]
    if meta["symbol"]!=symbol or meta["dataGranularity"]!="1d" or meta.get("currency")!="IDR":
        raise ValueError("Wrong instrument")
    q = chart["indicators"]["quote"][0]
    bars = {}
    for i,t in enumerate(chart["timestamp"]):
        d = dt.datetime.fromtimestamp(t,zone).date()
        o,h,l,c,v = [q[k][i] for k in ("open","high","low","close","volume")]
        if None in (o,h,l,c,v) or d>target or not all(map(math.isfinite,(o,h,l,c,v))):
            continue
        if 0<l<=min(o,c)<=max(o,c)<=h and v>=0:
            bars[d]=[t,o,h,l,c,v]
    return [bars[d] for d in sorted(bars)]

def refresh(code, old):
    # Recheck stale data even when an earlier attempt ran today.
    if old and bar_date(old[-1]) == target:
        return old, "unchanged"
    for period in ("5y", "1mo", "5d"):
        if "Yahoo" in blocked:
            break
        try:
            rows = history(code, period)
        except (OSError, ValueError, TypeError, KeyError, IndexError) as err:
            if code == "IHSG":
                print(period, type(err).__name__)
            continue
        if code == "IHSG":
            print("IHSG", period, bar_date(rows[-1]) if rows else "empty", "expected", target)
        if not rows or bar_date(rows[-1]) != target:
            if period == "5y" and code != "IHSG" and (not rows or (target-bar_date(rows[-1])).days > 25):
                break
            continue
        if period == "5y":
            if len(rows) < max(2, .85*len(old)):
                continue
            result = rows
        else:
            # Never splice a split-adjusted series onto a different price basis.
            if not old:
                break
            patch = {bar_date(r): r for r in rows}
            overlap = patch.get(bar_date(old[-1]))
            if not overlap or not math.isclose(overlap[4], old[-1][4], rel_tol=1e-5):
                continue
            result = old + [r for r in rows if bar_date(r)>bar_date(old[-1])]
        if len(result) < 2 or bar_date(result[-2]) != previous(target):
            continue
        return result, "updated"
    return old, "stale" if old else "missing"


def collect():
    root.mkdir(parents=True, exist_ok=True)
    from collections import Counter
    counts = Counter()
    import gzip
    stocks=json.loads(gzip.decompress(Path("dashboard.json.gz").read_bytes()))["screen"]
    codes = {r["code"] for r in stocks if re.fullmatch("[A-Z0-9]{4}",r["code"])}
    paths = {"IHSG":"indices/idx-composite-technical"}
    try:
        data=get("https://raw.githubusercontent.com/alvarobartt/investpy/master/investpy/resources/stocks.csv","Directory")
        for row in csv.DictReader(io.StringIO(data)):
            tag=row["tag"].split("?")[0]
            if row["country"]=="indonesia" and re.fullmatch("[a-z0-9-]+",tag) and row["symbol"] in codes:
                paths[row["symbol"]]="equities/"+tag+"-technical"
    except Exception as e:
        print("Directory unavailable",type(e).__name__)
    start=time.monotonic()
    seen=0
    priority=["IHSG","MDKA","BBRI","BBCA","IMPC","SSIA"]
    def age(c):
        p=root/(c+".json")
        return json.loads(p.read_text()).get("checked","") if p.exists() else ""
    for code in priority+sorted(codes-set(priority),key=lambda c:(age(c),c)):
        if time.monotonic()-start>3000 or "Yahoo" in blocked:
            break
        file=root/(code+".json")
        doc=json.loads(file.read_text()) if file.exists() else {"ticker":code}
        old=doc.get("daily",[])
        bars, status = refresh(code, old)
        counts[status] += 1
        if status in ("updated", "unchanged"):
            doc.update(daily=bars, checked=str(target))
        if code in paths:
            doc["path"]=paths[code]
        if doc.get("daily"):
            file.write_text(json.dumps(doc,separators=(",",":")))
        seen+=1
        if seen in (1,6) or seen%100==0:
            print(f"{seen} checked, {dict(counts)}",flush=True)
        time.sleep(1.25)
    print(f"{seen} checked, {dict(counts)}")
    report(root.parent, target, codes)

if __name__=="__main__":
    collect()
