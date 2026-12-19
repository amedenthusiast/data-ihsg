"""Collect daily history and optional published ratings. Keep providers separate."""
import csv, datetime as dt, html, io, json, math, re, time
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import quote
from urllib.error import HTTPError
from zoneinfo import ZoneInfo

zone = ZoneInfo("Asia/Jakarta")
today = dt.datetime.now(zone).date()
root = Path("archive/trends")
root.mkdir(exist_ok=True)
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

def history(code):
    symbol = "^JKSE" if code=="IHSG" else code+".JK"
    url = "https://query1.finance.yahoo.com/v8/finance/chart/"+quote(symbol)+"?interval=1d&range=5y"
    chart = json.loads(get(url,"Yahoo"))["chart"]["result"][0]
    meta = chart["meta"]
    if meta["symbol"]!=symbol or meta["dataGranularity"]!="1d" or meta.get("currency")!="IDR":
        raise ValueError("Wrong instrument")
    q = chart["indicators"]["quote"][0]
    bars = {}
    for i,t in enumerate(chart["timestamp"]):
        d = dt.datetime.fromtimestamp(t,zone).date()
        o,h,l,c,v = [q[k][i] for k in ("open","high","low","close","volume")]
        if None in (o,h,l,c,v) or d>today or not all(map(math.isfinite,(o,h,l,c,v))):
            continue
        if 0<l<=min(o,c)<=max(o,c)<=h and v>=0:
            bars[d]=[t,o,h,l,c,v]
    return [bars[d] for d in sorted(bars)]

def investing(code,path):
    page = get("https://id.investing.com/"+path,"Investing")
    clean = re.sub(r"<(script|style)\b[^>]*>.*?</\1>", " ",page,flags=re.S|re.I)
    clean = " ".join(html.unescape(re.sub("<[^>]*>", " ",clean)).split())
    symbol = "JKSE" if code=="IHSG" else code
    rating = r"\s+(Sangat Beli|Sangat Jual|Beli|Jual|Netral)"
    match = re.search(r"Ringkasan teknikal\s+"+symbol+r"\b.{0,450}?Harian"+rating+r"\s+Mingguan"+rating+r"\s+Bulanan"+rating,clean,re.I)
    if match:
        return dict(checked=dt.datetime.now(zone).isoformat(timespec="minutes"),ratings=list(match.groups()))

def collect():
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
    count=seen=ratings=0
    priority=["IHSG","MDKA","BBRI","BBCA","IMPC","SSIA"]
    def age(c):
        p=root/(c+".json")
        return json.loads(p.read_text()).get("checked","") if p.exists() else ""
    for code in priority+sorted(codes-set(priority),key=lambda c:(age(c),c)):
        if time.monotonic()-start>3000 or {"Yahoo","Investing"}<=blocked:
            break
        file=root/(code+".json")
        doc=json.loads(file.read_text()) if file.exists() else {"ticker":code}
        old=doc.get("daily",[])
        if "Yahoo" not in blocked:
            try:
                bars=history(code)
                if len(bars)>=2 and (not old or bars[-1][0]>=old[-1][0] and len(bars)>=.85*len(old)):
                    doc.update(daily=bars,checked=str(today))
                    count+=1
            except Exception as e:
                if seen<6: print(code,"Yahoo",str(e)[:80])
        if code in paths and "Investing" not in blocked:
            try:
                item=investing(code,paths[code])
                if item:
                    doc.update(investing=item,path=paths[code])
                    ratings+=1
            except Exception as e:
                if seen<6: print(code,"Investing",str(e)[:80])
        if doc.get("daily") or doc.get("investing"):
            file.write_text(json.dumps(doc,separators=(",",":")))
        seen+=1
        if seen in (1,6) or seen%100==0:
            print(f"{seen} checked, {count} prices, {ratings} ratings",flush=True)
        time.sleep(1.25)
    print(f"{seen} checked, {count} prices, {ratings} ratings")
    if not ratings: print("::warning::No new Investing.com ratings")
    if not count: raise SystemExit("No new Yahoo prices")

if __name__=="__main__":
    collect()
