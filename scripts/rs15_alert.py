"""GitHub Actions only. Private rows never go to logs or Actions cache."""
import json
import os
import re
import subprocess
from datetime import datetime, timedelta, date
from email.message import EmailMessage
from functools import lru_cache
from pathlib import Path
from zoneinfo import ZoneInfo
import requests
import gspread
from weekly_signals import read_bars
from idx_sessions import previous, session
from sfs275 import BUY, STRATEGY, activation, exit_state, valid_open, risk

TZ = ZoneInfo("Asia/Jakarta")
now = datetime.now(TZ)
today = now.date()
code = re.compile("[A-Z0-9]{4}")
root = Path("archive/trends")


def subject(t, p, kind=""):
    amount = f"{int(p):,}".replace(",", ".")
    action = "Jual" if kind else "Beli"
    suffix = f" ({kind})" if kind else ""
    return f"[Trading Bot] Sinyal {action} {t} di harga Rp. {amount},-{suffix}"


def private_book():
    return gspread.service_account_from_dict(json.loads(os.environ["BOT_SA_JSON"]),
        scopes=["https://www.googleapis.com/auth/spreadsheets"]).open_by_key(os.environ["BOT_SHEET_ID"])


def send(title, body):
    """Enqueue an immutable alert; Apps Script alone delivers by MailApp."""
    import hashlib
    queue=private_book().worksheet("RS15 Email")
    ident=hashlib.sha256((title+"\n"+body).encode()).hexdigest()
    if ident in queue.col_values(1):
        return
    queue.append_row([ident, datetime.now(TZ).isoformat(), title,
                      body+"\nData dapat terlambat. Tidak ada eksekusi broker.",
                      "QUEUED","",""],value_input_option="RAW")


def stamp(x):
    if isinstance(x, (int,float)):
        return datetime.fromtimestamp(x,TZ)
    return datetime.fromisoformat(x).astimezone(TZ)


def validate(rows):
    bars = sorted((d,float(o),float(l),float(c)) for d,o,l,c in rows
                  if d.date()==today and d<=now and o and l and c and 0<l<=min(o,c))
    # Compare to elapsed trading time, excluding the scheduled break.
    end = 11*60+30 if today.weekday()==4 else 720
    resume = 840 if today.weekday()==4 else 810
    minutes = now.hour*60+now.minute
    age = (now-bars[-1][0]).total_seconds()/60 if bars else 9999
    if bars and bars[-1][0].hour*60+bars[-1][0].minute<=end:
        age -= max(0,min(minutes,resume)-end)
    if not bars or age>25:
        raise ValueError("stale")
    return bars


@lru_cache(None)
def quotes(t):
    sym = "^JKSE" if t=="IHSG" else t+".JK"
    try:
        proc = subprocess.run(["idx","-o","json","stocks","intraday",t if t!="IHSG" else sym,"--interval","1m","--limit","500"],
                              capture_output=True,timeout=18,check=True,env={
                                  k:os.environ[k] for k in ("PATH","HOME")})
        doc = json.loads(proc.stdout)
        if doc.get("stale"):
            raise ValueError
        data = doc["data"]
        if data["symbol"] not in (sym,t):
            raise ValueError
        return validate((stamp(b["time"]),b["open"],b["low"],b["close"]) for b in data["bars"])
    except Exception:
        r = requests.get("https://query1.finance.yahoo.com/v8/finance/chart/"+sym,
                         params={"range":"1d","interval":"1m"},
                         headers={"User-Agent":"Mozilla/5.0"},timeout=12)
        r.raise_for_status()
        chart = r.json()["chart"]["result"][0]
        if chart["meta"]["symbol"] != sym:
            raise ValueError
        q = chart["indicators"]["quote"][0]
        return validate(zip(map(stamp,chart["timestamp"]),q["open"],q["low"],q["close"]))


def daily(t):
    return read_bars(json.loads((root/(t+".json")).read_text()))


def as_date(v):
    if isinstance(v,(int,float)):
        return date(1899,12,30)+timedelta(days=int(v))
    return date.fromisoformat(v)


def hit(bars, start, stop):
    return next(((ts,min(op,stop)) for ts,op,low,last in bars if ts>=start and low<=stop),None)


def scan_position(ws, i, row, ledger):
    t,buy,lot,_,sl,_,_,old,dt,_,_,status,tm,key,state,_ = row
    if not code.fullmatch(t) or not buy or not lot or not dt:
        return
    start = as_date(dt)
    if start>today:
        return
    if not sl:
        possible = [v[1] for k,v in ledger.items() if k.startswith("SFS275v11-") and k.endswith("-"+t) and v[0] in ("SENT","QUEUED")
                    and previous(start)==date.fromisoformat(k.split("-")[1]) and v[1]]
        if len(possible)!=1:
            raise ValueError("Specify initial stop in E")
        sl = possible[0]
        ws.update_cell(i,5,sl)
    if not 0<sl<buy or lot<=0:
        raise ValueError
    ident = f"{t}-{start}-{buy}-{lot}-{tm}"
    if ident==key and state in ("SENT","PENDING","QUEUED"):
        ws.update_cell(i,10,quotes(t)[-1][3])
        return
    bars = quotes(t)
    level,flip = exit_state(daily(t),start,buy,sl,old or 0,today)
    if level and level!=old:
        ws.update_cell(i,8,level)
    ws.update_cell(i,10,bars[-1][3])
    since = datetime.combine(start,datetime.min.time(),TZ)
    if tm:
        if isinstance(tm,str):
            tm = (datetime.fromisoformat("2000-01-01T"+tm)-datetime(2000,1,1)).total_seconds()/86400
        since += timedelta(seconds=round(tm*86400))
    elif start==today:
        since = datetime.fromisoformat(row[15]) if key==ident and row[15] else now
    found = hit(bars,since,max(sl,level))
    reason = "Trailing Stop" if level>sl else "Stop Loss"
    if start==today and not tm and bars[-1][3]<=max(sl,level):
        found = bars[-1][0],bars[-1][3]
    detail = f"Level {max(sl,level):g} tersentuh."
    if start<today and (flip or (today-start).days>=365) and (not found or found[0]>bars[0][0]):
        found = bars[0][0],bars[0][1]
        reason = "Trailing Stop" if flip else "Stop Loss"
        detail = "Supertrend bearish pada penutupan." if flip else "Batas waktu 365 hari (time stop)."
    check = since.isoformat() if start==today and not tm else now.isoformat()
    ws.update([[ident,"PENDING" if found else "OPEN",check]],f"N{i}:P{i}")
    if found:
        ts,price = found
        send(subject(t,price,reason),f"{STRATEGY} | {t} | {ts:%Y-%m-%d %H:%M} WIB | {reason}. {detail} "
             f"Harga indikatif {price:g}, terakhir {bars[-1][3]:g}. Periksa posisi dan likuiditas.")
        ws.update_cell(i,15,"QUEUED")


def entry_ok(s, bars):
    # Reject incomplete intraday histories and already breached stops.
    if not bars or bars[0][0].hour!=9 or bars[0][0].minute>5:
        raise ValueError("Opening bars unavailable")
    return valid_open(s,bars[0][1]) and min(b[2] for b in bars)>s["stop"]


def a3_lots(price, stop, equity, cash, used, positions):
    """A_scaled3. Reserve original structural risk even after the trail rises."""
    if positions >= 6 or not 0 < stop < price or min(equity, cash) <= 0:
        return 0
    budget = min(.03 * equity, max(0, .06 * equity - used))
    shares = min(budget / risk(price, stop), min(cash, .25 * equity) / (price * (1 + BUY)))
    lots = int(shares / 100)
    return lots if lots >= 2 else 0


def sizing(ws, rows, price, stop):
    # Optional private inputs. Never infer account equity from portfolio holdings.
    try:
        headers, values = ws.get("S1:T2", value_render_option="UNFORMATTED_VALUE")
        if headers != ["Equity IDR", "Cash IDR"]:
            return ""
        equity, cash = map(float, values)
        used = 0.
        count = 0
        for r in rows[1:]:
            if not r or not r[0] or (len(r)>11 and str(r[11]).strip().upper() in ("CLOSED","INVALIDATED")):
                continue
            buy, lots, sl = map(float, (r[1], r[2], r[4]))
            if not 0 < sl < buy or not lots > 0:
                return ""
            used += 100 * lots * risk(buy, sl)
            count += 1
        n = a3_lots(price, stop, equity, cash, used, count)
        return f"Simulasi dari Sheet1 S2:T2 dan posisi tercatat: {n} lot. Perbarui saldo dan hitung ulang setelah tiap transaksi."
    except (ValueError, TypeError, IndexError, OverflowError, gspread.exceptions.APIError):
        return ""


def message(s, key, day, op, size=""):
    f=s["flow"]
    return (f"{key} | {STRATEGY} | Setup A (3×) | Deep pullback | data {day}\n"
            f"Open {op:g} | close sinyal {s['close']:g} | Fib {s['fib']:.1%} | RSI {s['divergence']}\n"
            f"SL struktural {s['stop']:g} | +1R {activation(op,s['stop']):.2f} | Supertrend ATR(10) × 2,75\n"
            f"Proyeksi {s['target']:.2f} untuk validasi 2R, tanpa TP tetap. Maksimum 365 hari.\n"
            f"KSEI net 3M s.d. {f['period']} | ritel lokal −{f['retail']:.3f} pp | {f['institution']} +{f['increase']:.3f} pp\n"
            f"Risiko per lembar termasuk biaya {risk(op,s['stop']):.2f}. \n"
            "Risiko maks. 3% ekuitas per transaksi, total risiko awal terbuka maks. 6%. "
            "Alokasi maks. 25% per saham, dibatasi kas tersedia, maks. 6 posisi. Tanpa margin.\n"
            "Periksa harga dan saldo sebelum entry. Minimum 2 lot.\n"
            + (size or f"Lot pribadi belum dihitung. Contoh dengan ekuitas dan kas Rp100 juta tanpa posisi: {a3_lots(op,s['stop'],1e8,1e8,0,0)} lot."))



def main():
    if not session(today):
        print("Non-trading day: no market alerts")
        return
    book = private_book()
    ws, log = book.worksheet("Sheet1"), book.worksheet("RS15")
    rows = ws.get("A1:Q",value_render_option="UNFORMATTED_VALUE")
    if rows[0][11:15]!=["Status","Match Time (WIB)","Alert ID","Alert State"]:
        raise ValueError
    ledger = {r[0]:(r[1],r[2] if len(r)>2 else None) for r in
              log.get("A2:C",value_render_option="UNFORMATTED_VALUE") if len(r)>=2}
    blocked = set()
    cleared = set()
    errors = 0
    intra = 9<=now.hour<17
    for i,r in enumerate(rows[1:],2):
        row = list(r[:16])+[""]*(16-len(r[:16]))
        if not row[0]:
            continue
        t = str(row[0]).strip().upper()
        row[0] = t
        if str(row[11]).strip().upper() in ("CLOSED","INVALIDATED"):
            if any(row[13:]):
                ws.update_cell(i,17,str(today))
                ws.batch_clear([f"N{i}:P{i}"])
            if any(row[13:]) or (len(r)>16 and r[16] and as_date(r[16])==today) or (row[8] and as_date(row[8])==today):
                cleared.add(t)
                blocked.add(t)
            continue
        blocked.add(t)
        if intra and (now.hour,now.minute)>=(9,10) and (now.hour,now.minute)<=(16,35):
            try:
                scan_position(ws,i,row,ledger)
            except Exception:
                errors += 1
    if cleared:
        # Suppress unsent alerts for closed/invalidated positions. Delivered
        # messages remain an audit trail; the tracker cache is purged below.
        queue=book.worksheet("RS15 Email")
        for i,r in enumerate(queue.get("A2:E"),2):
            if len(r)>=5 and r[4]=="QUEUED" and any(
                f" {t} di harga" in r[2] for t in cleared):
                queue.update_cell(i,5,"CANCELLED")
        keep = {k:v for k,v in ledger.items() if k.split("-")[-1] not in cleared}
        data = [[k,*v] for k,v in keep.items()]+[["","",""]]*(len(ledger)-len(keep))
        if data:
            log.update(data,"A2:C"+str(len(data)+1))
        ledger = keep
    if os.environ.get("SCREEN")=="yes" and intra and (now.hour,now.minute)>=(9,10):
        feed = json.loads(Path("feed/signals.json").read_text())
        day = date.fromisoformat(feed["session"])
        if feed.get("status") == "STALE" and not feed["signals"]:
            print("::warning::Buy screening paused: incomplete IHSG archive")
            if errors:
                raise RuntimeError
            return
        if feed["strategy"]!=STRATEGY or min(feed["coverage"]["eligible"],feed["coverage"]["flow_covered"])<100:
            raise ValueError("feed integrity")
        # Check archive for intervening sessions, including after public holidays.
        index=daily("IHSG")
        prior=index[index.index.date<today]
        if prior.empty or day!=prior.index[-1].date() or day != previous(today):
            if errors:
                raise RuntimeError
            return
        prefix = "SFS275v11-"+day.strftime("%Y%m%d")+"-"
        current = {k:v for k,v in ledger.items() if k.startswith(prefix)}
        def save():
            values = [[k,*v] for k,v in current.items()]
            values += [["","",""]]*max(0,len(ledger)-len(values))
            if values:
                log.update(values,"A2:C"+str(len(values)+1))
        save()
        for s in feed["signals"] if feed["market_open_for_signals"] else []:
            t = s["ticker"]
            key = prefix+t
            if not code.fullmatch(t) or not s["flow"]["passed"] or not 0<s["stop"]<s["close"]<s["target"]:
                continue
            if t in blocked or current.get(key,[""])[0]=="INVALIDATED":
                if key in current and t not in cleared:
                    current[key] = ("INVALIDATED","")
                    save()
                continue
            try:
                if key in current or len(blocked)>=6:
                    continue
                bars=quotes(t)
                if not entry_ok(s,bars):
                    current[key]=("INVALIDATED","")
                    save()
                    continue
                op=bars[0][1]
                msg=message(s,key,day,op,sizing(ws,rows,op,s["stop"]))
                current[key] = ("PENDING",s["stop"])
                save()
                send(subject(t,op),msg)
                current[key] = ("QUEUED",s["stop"])
                save()
            except Exception:
                errors += 1
    if errors:
        raise RuntimeError


if __name__=="__main__":
    try:
        main()
    except Exception:
        raise SystemExit("Check private sheet, pending delivery, market data and credentials.") from None
