"""Build dashboard and Stock Detail snapshots from official exchange reports."""
import argparse
import gzip
import json
import math
import re
from datetime import datetime, timezone
from pathlib import Path

from openpyxl import load_workbook
from ownership_history import remember, remember_shareholders, remember_types

def number(value):
    if value is None or isinstance(value, bool):
        return None
    try:
        return float(str(value).replace(",", "").rstrip("%"))
    except ValueError:
        return None


def files(root, pattern):
    return sorted(root.rglob(pattern), key=lambda p: (p.name, -len(p.parts)))


def read_xlsx(path):
    with path.open("rb") as source:
        workbook = load_workbook(source, read_only=True, data_only=True, keep_links=False)
        try:
            yield from workbook.active.values
        finally:
            workbook.close()


def date_label(value):
    return value.date().isoformat() if isinstance(value, datetime) else str(value)[:10]


def publish(payload, key, rows, periods):
    payload[key] = rows
    payload["sources"][key] = {
        "period": " / ".join(periods),
        "update": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


def ownership5(path):
    records = []
    dates = []
    for row in read_xlsx(path):
        if len(row) < 17:
            continue
        if row[1] == "Kode Efek":
            dates = [datetime.strptime(str(row[i]).split()[-1], "%d-%b-%Y").date().isoformat() for i in (11, 14)]
        code, name = row[1], row[4]
        if not code or not name or not re.fullmatch(r"[A-Z0-9]{4}", str(code)):
            continue
        before, after = number(row[13]), number(row[16])
        if before is None and after is None:
            continue
        origin = {"L": "Lokal", "F": "Asing"}.get(str(row[10]).strip().upper(), "—")
        status = "New" if (before or 0) == 0 else "Exited" if (after or 0) == 0 else "Existing"
        record = [code, str(name).strip(), origin, "—", after, before, status, number(row[15]), number(row[12])]
        if row[0] is not None:
            records.append(record)
    if not records or len(dates) != 2 or dates[0] >= dates[1]:
        raise ValueError(f"No 5% records in {path.name}")
    return records, dates



TICKER = re.compile(r"[A-Z0-9]{4}")
CATEGORIES = "CP PF IB ID MF OT SC FD IS".split()
SCREENER_FIELDS = [
    ("Saham tercatat", "shares", "#,###"),
    ("Saham tanpa warkat", "scripless", "#,###"),
    ("Porsi tanpa warkat", "scriplessPct", "0.00%"),
    ("Asing ≥5% (scripless)", "foreignLarge", "0.00%"),
    ("Lokal ≥5% (scripless)", "localLarge", "0.00%"),
    ("Individu (scripless)", "retail", "0.00%"),
    ("Porsi asing (scripless)", "foreignPct", "0.00%"),
    ("Porsi lokal (scripless)", "localPct", "0.00%"),
    ("Δ porsi asing (pp)", "foreignChangePP", "0.00"),
]


def ownership1(path):
    groups = {}
    columns = {}
    for row in read_xlsx(path):
        if row[0] == "DATE":
            columns = {label: idx for idx, label in enumerate(row) if label}
            continue
        if not columns or not isinstance(row[0], datetime):
            continue
        code = str(row[columns["SHARE_CODE"]]).strip()
        name = str(row[columns["INVESTOR_NAME"]] or "").strip()
        if not TICKER.fullmatch(code) or not name:
            continue
        kind_col = "INVESTOR_CLASSIFICATION" if "INVESTOR_CLASSIFICATION" in columns else "INVESTOR_TYPE"
        kind = row[columns[kind_col]] or "—"
        home = str(row[columns["LOCAL_FOREIGN"]] or "").strip().upper()
        home = {"L": "Lokal", "F": "Asing", "A": "Asing"}.get(home, "—")
        percent = number(row[columns["PERCENTAGE"]])
        quantity = number(row[columns["TOTAL_HOLDING_SHARES"]])
        if percent is None or not 0 <= percent <= 100 or quantity is None or quantity < 0:
            continue
        identity = (code, " ".join(name.casefold().split()), home)
        day = date_label(row[0])
        records = groups.setdefault(day, {})
        previous = records.get(identity)
        if previous:
            name, home, kind = previous[:3] if previous[4] >= quantity else (name, home, kind)
            percent += previous[3]
            quantity += previous[4]
        records[identity] = (name, home, kind, percent, quantity)
    if len(groups) != 1:
        raise ValueError(f"Expected one reporting period in {path.name}")
    return next(iter(groups.items()))


def investor_type(path):
    period = set()
    rows = {}
    layout = {}
    for row in read_xlsx(path):
        if row[0] == "DATE" and row[1] == "STOCK_CODE":
            layout = {label: row.index(label) for label in ("NUMBER_OF_SHARES", "TOTAL SCRIPLESS", "DOMESTIC", "FOREIGN")}
            continue
        if not layout or not isinstance(row[0], datetime) or not TICKER.fullmatch(str(row[1])):
            continue
        groups = {}
        for home in ("DOMESTIC", "FOREIGN"):
            offset = layout[home]
            values = [number(value) for value in row[offset:offset + 18]]
            if len(values) != 18 or any(value is None or not math.isfinite(value) or value < 0 for value in values):
                raise ValueError(f"Invalid investor-type counts in {path.name}")
            groups[home] = dict(zip("CP FD IB ID IS MF OT PF SC".split(), zip(values[::2], values[1::2])))
        shares = number(row[layout["NUMBER_OF_SHARES"]])
        scripless = number(row[layout["TOTAL SCRIPLESS"]])
        local, foreign = (sum(sum(pair) for pair in groups[home].values()) for home in groups)
        if not shares or not scripless or not all(math.isfinite(value) for value in (shares, scripless)):
            continue
        if scripless != local + foreign or not 0 < scripless <= shares:
            continue
        period.add(date_label(row[0]))
        rows[row[1]] = {
            "shares": shares, "scripless": scripless, "scriplessPct": scripless / shares,
            "localLarge": sum(pair[1] for pair in groups["DOMESTIC"].values()) / scripless,
            "foreignLarge": sum(pair[1] for pair in groups["FOREIGN"].values()) / scripless,
            "retail": (sum(groups["DOMESTIC"]["ID"]) + sum(groups["FOREIGN"]["ID"])) / scripless,
            "localPct": local / scripless, "foreignPct": foreign / scripless,
            "types": groups,
        }
    if len(period) != 1 or not rows:
        raise ValueError(f"Unexpected investor-type format in {path.name}")
    return period.pop(), rows


def monthly(root, suffix, read):
    paths = {p.name: p for p in files(root, f"peng-????-??-*-{suffix}.xlsx")}
    reports = {}
    by_month = {}
    for name, path in paths.items():
        month = name[5:12]
        revision = int(name[13:].split("-", 1)[0])
        previous = by_month.get(month)
        if previous is None or revision > previous[0]:
            by_month[month] = (revision, path)
    for month in sorted(by_month)[-14:]:
        _, path = by_month[month]
        name = path.name
        period, rows = read(path)
        if period[:7] != name[5:12]:
            raise ValueError(f"Reporting month disagrees with filename: {name}")
        reports[period] = rows
    return sorted(reports.items())


def issuer_names(root):
    reports = files(root, "peng-????-??-*-klasifikasi.xlsx")
    if not reports:
        return {}
    return {row[1]: str(row[2]).strip() for row in read_xlsx(reports[-1])
            if isinstance(row[0], datetime) and TICKER.fullmatch(str(row[1])) and row[2]}


def ownership_changes(older, newer):
    rows = []
    for key in sorted(older.keys() | newer.keys()):
        old, new = older.get(key), newer.get(key)
        name, home, kind, *_ = new or old
        rows.append([key[0], name, home, kind, new[3] if new else None, old[3] if old else None,
                     "Existing" if new and old else "New" if new else "Exited",
                     new[4] if new else None, old[4] if old else None])
    return rows


def fresh(payload, key, dates):
    current = payload["sources"].get(key, {}).get("period", "")
    prior = current.split(" / ")
    if dates[-1] != prior[-1]:
        return dates[-1] > prior[-1]
    return dates[0] >= prior[0]


def update(payload, key, rows, dates):
    if fresh(payload, key, dates) and (rows != payload.get(key) or
            " / ".join(dates) != payload["sources"].get(key, {}).get("period")):
        publish(payload, key, rows, dates)


def load_snapshot(path, fallback):
    return json.loads(gzip.decompress(path.read_bytes())) if path.is_file() else fallback


def store_snapshot(path, data):
    raw = json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()
    zipped = gzip.compress(raw, mtime=0)
    if not path.is_file() or gzip.decompress(path.read_bytes()) != raw:
        temporary = path.with_suffix(".tmp")
        temporary.write_bytes(zipped)
        temporary.replace(path)


def preceding_month(period):
    year, month = map(int, period[:7].split("-"))
    return f"{year if month > 1 else year - 1:04}-{month - 1 or 12:02}"


def attach_type_history(summary, candidates):
    current = summary.get("period")
    if not current:
        return
    target = preceding_month(current)
    matches = [(date, records) for date, records in candidates if date and date[:7] == target and records]
    if matches:
        date, records = max(reversed(matches), key=lambda candidate: candidate[0])
        summary.update(previousTypePeriod=date, previousTypes=records)


def build(folder, dashboard, summaries, type_baseline=None):
    payload = load_snapshot(dashboard, {"sources": {}})
    summary = load_snapshot(summaries, {"stocks": {}})
    remember_shareholders(payload)
    remember_types(summary)
    type_history = summary["typeHistory"]
    reports = files(folder, "peng-????-??-??-*-lima-persen.xlsx")
    if reports:
        path = reports[-1]
        rows, dates = ownership5(path)
        if dates[-1] != path.name[5:15]:
            raise ValueError(f"Reporting day disagrees with filename: {path.name}")
        update(payload, "own5", rows, dates)
    reports = monthly(folder, "satu-persen", ownership1)
    ownership_history = payload.setdefault("ownershipHistory", {}).setdefault("own1", {})
    for date, positions in reports:
        remember(ownership_history, date, [[key[0], *position] for key, position in sorted(positions.items())])
    if len(reports) >= 2:
        (before, older), (after, newer) = reports[-2:]
        update(payload, "own1", ownership_changes(older, newer), [before, after])
    reports = monthly(folder, "tipe", investor_type)
    candidates = []
    if type_baseline and type_baseline.is_file():
        baseline = load_snapshot(type_baseline, {})
        candidates.append((baseline.get("period"), baseline.get("types")))
    candidates.append((summary.get("previousTypePeriod"), summary.get("previousTypes")))
    candidates.append((summary.get("period"), {code: value["types"] for code, value in
                       summary["stocks"].items() if "types" in value}))
    candidates.extend((date, {code: value["types"] for code, value in values.items()}) for date, values in reports)
    if reports:
        period, records = reports[-1]
        earlier = reports[-2][1] if len(reports) >= 2 and reports[-2][0][:7] == preceding_month(period) else {}
        if fresh(payload, "screen", [period]):
            names = {row["code"]: row["name"] for row in payload.get("screen", [])}
            names.update(issuer_names(folder))
            catalogue = [[label, "IDX · Tipe Investor", key, "SORT", style, "VALUE"]
                         for label, key, style in SCREENER_FIELDS]
            screen = []
            stocks = {}
            for code, values in sorted(records.items()):
                row = {"code": code, "name": names.get(code, code)}
                row.update({label: values[key] for label, key, _ in SCREENER_FIELDS if key in values})
                if code in earlier:
                    previous = earlier[code]
                    row["Δ porsi asing (pp)"] = 100 * (values["foreignPct"] - previous["foreignPct"])
                    values["scriplessChange"] = values["scripless"] - previous["scripless"]
                    values["scriplessPctChange"] = values["scripless"] / previous["scripless"] - 1
                    values["foreignChangePP"] = row["Δ porsi asing (pp)"]
                screen.append(row)
                stocks[code] = values
            payload["catalogue"] = catalogue
            payload["screenerPeriods"] = {"IDX · Tipe Investor": period}
            update(payload, "screen", screen, [period])
            summary = {"period": period, "stocks": stocks}
    attach_type_history(summary, candidates)
    summary["typeHistory"] = type_history
    for date, positions in candidates:
        remember(type_history, date, positions)
    remember_types(summary)
    remember_shareholders(payload)
    store_snapshot(dashboard, payload)
    store_snapshot(summaries, summary)
    print({key: len(payload.get(key, [])) for key in ("own5", "own1", "screen")})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("dashboard", type=Path)
    parser.add_argument("summaries", type=Path)
    parser.add_argument("--type-baseline", type=Path)
    args = parser.parse_args()
    build(args.folder, args.dashboard, args.summaries, args.type_baseline)


if __name__ == "__main__":
    main()
