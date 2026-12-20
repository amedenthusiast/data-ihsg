"""Extend the dashboard's rolling KSEI history using month-end files."""
import csv
import io
import zipfile
from urllib.request import Request, urlopen


def extend(hist, index):
    dates = index.to_series().groupby(index.to_period("M")).last()
    first = min(d for rows in hist.values() for d, _ in rows)
    for day in dates:
        if str(day.date()) >= first:
            continue
        name = f"BalanceposEfek{day:%Y%m%d}.zip"
        for base in ["https://web.ksei.co.id/Download/", "https://www.ksei.co.id/storage/download/"]:
            try:
                req = Request(base+name,headers={"User-Agent":"Mozilla/5.0"})
                with urlopen(req, timeout=6) as resp:
                    z = zipfile.ZipFile(io.BytesIO(resp.read(12000000)))
                file = next(i for i in z.infolist() if i.filename.lower().endswith(".txt") and i.file_size<30000000)
                rows = csv.DictReader(io.StringIO(z.read(file).decode("utf-8-sig","replace")), delimiter="|")
                data = {}
                for row in rows:
                    if row["Type"]=="EQUITY":
                        data[row["Code"].strip()] = [int(row[o+" "+k].replace(",","") or 0)
                            for o in ("Local","Foreign") for k in "CP PF IB ID MF OT SC FD IS".split()]
                if len(data)<300:
                    continue
                for t,v in data.items():
                    hist.setdefault(t,[]).append((str(day.date()),v))
                break
            except Exception as exc:
                if "www." in base:
                    print("Unavailable",name,str(exc)[:85])
