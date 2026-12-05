"""Restore ownership history from snapshot commits or official IDX workbooks."""
import argparse
import gzip
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from build_data import investor_type, load_snapshot, ownership1, ownership5, store_snapshot
from detail_data import classification_report
from ownership_history import remember, remember_classification, remember_shareholders, remember_types


COLLECTORS = {
    "dashboard.json.gz": remember_shareholders,
    "details.json.gz": remember_classification,
    "summary.json.gz": remember_types,
}
REPORT_NAME = re.compile(
    r"peng-(?P<period>\d{4}-\d{2}(?:-\d{2})?)-(?P<revision>\d+)-"
    r"(?P<kind>lima-persen|satu-persen|tipe|klasifikasi)\.xlsx", re.I,
)
PARSERS = {
    "lima-persen": ownership5,
    "satu-persen": ownership1,
    "tipe": investor_type,
    "klasifikasi": classification_report,
}


def restore_commits(snapshot, documents):
    for name, collect in COLLECTORS.items():
        versions = subprocess.check_output(
            ["git", "log", "--reverse", "--format=%H", "--", name], cwd=snapshot, text=True,
        ).splitlines()
        for sha in versions:
            blob = subprocess.check_output(["git", "show", f"{sha}:{name}"], cwd=snapshot)
            collect(json.loads(gzip.decompress(blob)), documents[name])
        collect(documents[name])
        print(f"{name}: restored history from {len(versions)} validated versions")


def import_reports(folder, documents):
    if not folder.is_dir():
        raise ValueError(f"Report directory does not exist: {folder}")

    # Select the highest numbered official revision for each filename period.
    reports = {}
    for path in sorted(folder.rglob("*")):
        match = REPORT_NAME.fullmatch(path.name)
        if not match or not path.is_file():
            continue
        period = match["period"]
        kind = match["kind"].lower()
        if (kind == "lima-persen") != (len(period) == 10):
            continue
        revision = int(match["revision"])
        previous = reports.get((kind, period))
        if previous is None or revision > previous[0]:
            reports[kind, period] = (revision, path)
    if not reports:
        raise ValueError(f"No recognized IDX ownership XLSX files found in {folder}")

    for (kind, period), (_, path) in sorted(reports.items()):
        try:
            first, second = PARSERS[kind](path)
        except (OSError, ValueError, TypeError, KeyError, IndexError, OverflowError) as error:
            raise ValueError(f"{path.name}: {error}") from error
        date = second[-1] if kind == "lima-persen" else first
        if date[:len(period)] != period:
            raise ValueError(f"{path.name}: report date {date} disagrees with filename")

        if kind == "lima-persen":
            report = {"sources": {"own5": {"period": " / ".join(second)}}, "own5": first}
            remember_shareholders(report, documents["dashboard.json.gz"])
        elif kind == "satu-persen":
            history = documents["dashboard.json.gz"].setdefault("ownershipHistory", {}).setdefault("own1", {})
            remember(history, date, [[identity[0], *position] for identity, position in sorted(second.items())])
        elif kind == "tipe":
            history = documents["summary.json.gz"].setdefault("typeHistory", {})
            remember(history, date, {code: row["types"] for code, row in second.items()})
        else:
            history = documents["details.json.gz"].setdefault("investorHistory", {})
            positions = {
                code: [[origin.title(), label, shares] for (origin, label), shares in sorted(row.items()) if shares]
                for code, row in second.items()
            }
            remember(history, date, {code: rows for code, rows in positions.items() if rows})
        print(f"{path.name}: parsed {date}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path, help="Directory containing the validated snapshot JSON.gz files")
    parser.add_argument("--reports", type=Path, help="Import local official XLSX files instead of reading Git history")
    args = parser.parse_args()

    documents = {}
    for name in COLLECTORS:
        target = args.snapshot / name
        if not target.is_file():
            parser.error(f"Snapshot file not found: {target}")
        documents[name] = load_snapshot(target, {})

    try:
        if args.reports is None:
            restore_commits(args.snapshot, documents)
        else:
            import_reports(args.reports, documents)
    except ValueError as error:
        parser.error(str(error))

    # Validate the complete batch before replacing any of the snapshot files.
    for document in documents.values():
        json.dumps(document, ensure_ascii=False, allow_nan=False)
    for name, current in documents.items():
        store_snapshot(args.snapshot / name, current)
        print(name)
        for source, history in current.get("ownershipHistory", {}).items():
            print(f"  {source}: {', '.join(sorted(history))}")
        for source in ("typeHistory", "investorHistory"):
            if source in current:
                print(f"  {source}: {', '.join(sorted(current[source]))}")


if __name__ == "__main__":
    main()
