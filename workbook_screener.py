"""Read criteria from Excel and match them to the previously published ticker data."""
import argparse
import gzip
import json
from pathlib import Path

from openpyxl import load_workbook

from build_data import store_snapshot

DATASETS = {"Master", "Stockbit", "Balance_Analysis", "Investor_Type_Analysis", "Scripless"}
LABELS = {
    "Price Neeeded to Enter FTSE Universe": "FTSE - Price Needed to Enter FTSE Universe",
    "Price / FTSE Universe Exit Ratio": "FTSE - Price / FTSE Universe Exit Ratio",
    "Price Needed to Downgrade to FTSE Mid Cap": "FTSE - Price Needed to Downgrade to FTSE Mid Cap",
    "Price / FTSE Mid Cap Downgrade Ratio": "FTSE - Price / FTSE Mid Cap Downgrade Ratio",
}


def extract(path, modified):
    workbook = load_workbook(path, read_only=True, data_only=True, keep_links=False)
    try:
        rows = workbook["Screener"].iter_rows(min_row=4, min_col=2, max_col=7, values_only=True)
        criteria, seen, labels = [], set(), set()
        for label, dataset, column, mode, shape, kind in rows:
            if label == "Screener Sets":
                break
            if not isinstance(label, str) or dataset not in DATASETS or not isinstance(column, str):
                continue
            key = (dataset, column.casefold(), label.casefold())
            if key in seen:
                continue
            seen.add(key)
            label = LABELS.get(column, label)
            if label.casefold() in labels:
                label += f" ({dataset})"
            if label.casefold() in labels:
                label += f" · {column}"
            labels.add(label.casefold())
            criteria.append([label, dataset, column, mode, shape, kind])
        if not criteria:
            raise ValueError("No recognised criteria in the Screener sheet")
        return {"catalogue": criteria, "modified": modified}
    finally:
        workbook.close()


def read_gzip(path):
    with gzip.open(path, "rt", encoding="utf-8") as source:
        return json.load(source)


def build(manifest, public, extras, output):
    source = read_gzip(public)
    extras = read_gzip(extras)
    old_columns = {(dataset, column.casefold()): label for label, dataset, column, *_ in source["catalogue"]}
    mapping = {label: old_columns.get((dataset, column.casefold()), label)
               for label, dataset, column, *_ in manifest["catalogue"]}
    supplemental_fields = {
        "1M Reksadana Foreign Accum": "#,###",
        "%1M Reksadana Foreign Accum": "0.00%",
        "No. of Shares held by ETF": "#,###",
        "% Shares held by ETF": "0.00%",
    }
    supplementary = [[label, "Snapshot historis", label, "SORT", shape, "VALUE"]
                     for label, shape in supplemental_fields.items() if label not in mapping]
    mapping.update({label: label for label, *_ in supplementary})
    stocks = {}
    for row in source["screen"]:
        code = row["code"]
        supplemental = extras.get(code, {})
        stocks[code] = {label: row.get(old, supplemental.get(old, supplemental.get(label)))
                        for label, old in mapping.items()
                        if row.get(old, supplemental.get(old, supplemental.get(label))) is not None}
    available = {key for row in stocks.values() for key in row}
    store_snapshot(output, {**manifest, "supplementary": supplementary, "stocks": stocks, "periods": source.get("screenerPeriods", {}),
                            "missing": [label for label in mapping if label not in available]})
    print(f"{len(mapping)} criteria, {len(available)} with previously published values, {len(stocks)} tickers")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    read = commands.add_parser("extract")
    read.add_argument("workbook", type=Path)
    read.add_argument("manifest", type=Path)
    read.add_argument("--modified", required=True)
    compose = commands.add_parser("build")
    for argument in ("manifest", "public", "extras", "output"):
        compose.add_argument(argument, type=Path)
    compose.add_argument("--previous", type=Path)
    args = parser.parse_args()
    if args.action == "extract":
        result = extract(args.workbook, args.modified)
        args.manifest.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    else:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        if args.previous and args.previous.is_file():
            previous = read_gzip(args.previous)
            if (previous.get("modified") or "") > (manifest.get("modified") or ""):
                manifest = {key: previous[key] for key in ("catalogue", "modified")}
        build(manifest, args.public, args.extras, args.output)


if __name__ == "__main__":
    main()

